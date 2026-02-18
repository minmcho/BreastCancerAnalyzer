"""Analysis API routes — classification, segmentation, survival, and reporting."""

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.security import get_current_user
from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.models.analysis import PatientCase, AnalysisResult
from backend.app.schemas.analysis import (
    PatientCaseCreate,
    PatientCaseResponse,
    ClassificationRequest,
    ClassificationResult,
    SegmentationResult,
    SurvivalRequest,
    SurvivalResult,
    AnalysisResponse,
    LLMReportRequest,
    LLMReportResponse,
)
from backend.app.services.ai.classifier import classifier
from backend.app.services.ai.segmentation import segmenter
from backend.app.services.ai.survival import survival_analyzer
from backend.app.services.ai.llm_service import llm_service

router = APIRouter(prefix="/analysis", tags=["Analysis"])


async def _resolve_user_id(user: dict, db: AsyncSession) -> int:
    """Resolve the database user ID from the JWT token payload."""
    result = await db.execute(select(User).where(User.email == user["email"]))
    db_user = result.scalar_one_or_none()
    if db_user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return db_user.id


@router.post("/patients", response_model=PatientCaseResponse)
async def create_patient_case(
    data: PatientCaseCreate,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new patient case for analysis."""
    user_id = await _resolve_user_id(user, db)
    case = PatientCase(
        patient_id=data.patient_id,
        user_id=user_id,
        age=data.age,
        gender=data.gender,
        clinical_notes=data.clinical_notes,
    )
    db.add(case)
    await db.flush()
    await db.refresh(case)
    return PatientCaseResponse.model_validate(case)


@router.get("/patients", response_model=list[PatientCaseResponse])
async def list_patient_cases(
    skip: int = 0,
    limit: int = 50,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List patient cases."""
    result = await db.execute(
        select(PatientCase).offset(skip).limit(limit).order_by(PatientCase.created_at.desc())
    )
    return [PatientCaseResponse.model_validate(c) for c in result.scalars().all()]


@router.post("/classify", response_model=AnalysisResponse)
async def classify_image(
    case_id: int = Form(...),
    model_preference: str = Form("ensemble"),
    include_segmentation: bool = Form(True),
    image: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a histopathology image and get classification results.

    Supports JPEG, PNG, TIFF image formats.
    Uses ensemble of ViT and Qwen2.5-VL models.
    """
    # Verify case exists
    case = await db.get(PatientCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Patient case not found")

    # Save uploaded image
    upload_dir = Path(settings.UPLOAD_DIR) / "images"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_ext = Path(image.filename or "image.png").suffix
    file_id = uuid.uuid4().hex[:12]
    image_path = upload_dir / f"{file_id}{file_ext}"

    with open(image_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    # Classification
    cls_result = await classifier.classify_image(str(image_path))

    # Optional segmentation
    seg_result = None
    if include_segmentation:
        seg_result = await segmenter.segment_image(str(image_path))

    # Save to database
    analysis = AnalysisResult(
        case_id=case_id,
        analysis_type="classification",
        model_used=cls_result["model_used"],
        prediction=cls_result["prediction"],
        confidence=cls_result["confidence"],
        class_probabilities=cls_result["class_probabilities"],
        input_image_path=str(image_path),
        processing_time_ms=cls_result["processing_time_ms"],
    )

    if seg_result:
        analysis.segmentation_mask_path = seg_result["mask_path"]
        analysis.tumor_area_px = seg_result["tumor_area_px"]

    db.add(analysis)
    await db.flush()
    await db.refresh(analysis)

    response = AnalysisResponse(
        id=analysis.id,
        case_id=case_id,
        analysis_type="classification",
        classification=ClassificationResult(
            prediction=cls_result["prediction"],
            confidence=cls_result["confidence"],
            class_probabilities=cls_result["class_probabilities"],
            model_used=cls_result["model_used"],
            processing_time_ms=cls_result["processing_time_ms"],
        ),
        created_at=analysis.created_at,
    )

    if seg_result:
        response.segmentation = SegmentationResult(
            mask_url=f"/api/v1/files/{Path(seg_result['mask_path']).name}",
            tumor_area_px=seg_result["tumor_area_px"],
            overlay_url=f"/api/v1/files/{Path(seg_result['overlay_path']).name}",
        )

    return response


@router.post("/segment")
async def segment_image(
    case_id: int = Form(...),
    image: UploadFile = File(...),
    auto_detect: bool = Form(True),
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Segment tumor regions in a histopathology image using SAM2."""
    case = await db.get(PatientCase, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Patient case not found")

    upload_dir = Path(settings.UPLOAD_DIR) / "images"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_ext = Path(image.filename or "image.png").suffix
    file_id = uuid.uuid4().hex[:12]
    image_path = upload_dir / f"{file_id}{file_ext}"

    with open(image_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    result = await segmenter.segment_image(str(image_path), auto_detect=auto_detect)

    analysis = AnalysisResult(
        case_id=case_id,
        analysis_type="segmentation",
        model_used=result["model_used"],
        segmentation_mask_path=result["mask_path"],
        tumor_area_px=result["tumor_area_px"],
        input_image_path=str(image_path),
        output_image_path=result["overlay_path"],
        processing_time_ms=result["processing_time_ms"],
        result_metadata={
            "circularity": result["circularity"],
            "solidity": result["solidity"],
            "aspect_ratio": result["aspect_ratio"],
            "num_regions": result["num_regions"],
        },
    )
    db.add(analysis)
    await db.flush()
    await db.refresh(analysis)

    return {
        "id": analysis.id,
        "case_id": case_id,
        **result,
        "mask_url": f"/api/v1/files/{Path(result['mask_path']).name}",
        "overlay_url": f"/api/v1/files/{Path(result['overlay_path']).name}",
    }


@router.post("/survival", response_model=SurvivalResult)
async def predict_survival(
    data: SurvivalRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Predict patient survival outcomes based on clinical features."""
    case = await db.get(PatientCase, data.case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Patient case not found")

    result = await survival_analyzer.predict_survival(
        age=data.age or case.age,
        tumor_size_cm=data.tumor_size_cm,
        tumor_grade=data.tumor_grade,
        lymph_nodes_positive=data.lymph_nodes_positive,
        er_status=data.er_status,
        pr_status=data.pr_status,
        her2_status=data.her2_status,
        stage=data.stage,
    )

    # Save to database
    analysis = AnalysisResult(
        case_id=data.case_id,
        analysis_type="survival",
        model_used="cox_baseline",
        survival_months=result["survival_months_median"],
        survival_probability=result["survival_probability_5yr"],
        risk_score=result["risk_score"],
        result_metadata=result,
    )
    db.add(analysis)
    await db.flush()

    return SurvivalResult(**result)


@router.post("/report", response_model=LLMReportResponse)
async def generate_report(
    data: LLMReportRequest,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate an AI-powered medical report for a patient case."""
    case = await db.get(PatientCase, data.case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Patient case not found")

    # Gather all analyses for this case
    result = await db.execute(
        select(AnalysisResult).where(AnalysisResult.case_id == data.case_id)
    )
    analyses = result.scalars().all()

    classification = None
    segmentation = None
    survival = None

    for a in analyses:
        if a.analysis_type == "classification":
            classification = {
                "prediction": a.prediction,
                "confidence": a.confidence,
                "class_probabilities": a.class_probabilities,
                "model_used": a.model_used,
            }
        elif a.analysis_type == "segmentation":
            segmentation = a.result_metadata or {}
            segmentation["tumor_area_px"] = a.tumor_area_px
        elif a.analysis_type == "survival":
            survival = a.result_metadata

    patient_info = {
        "patient_id": case.patient_id,
        "age": case.age,
        "gender": case.gender,
        "clinical_notes": case.clinical_notes,
    }

    report = await llm_service.generate_report(
        classification_result=classification,
        segmentation_result=segmentation,
        survival_result=survival,
        patient_info=patient_info,
        report_type=data.report_type,
        model=data.model,
    )

    return LLMReportResponse(**report)


@router.get("/results/{case_id}", response_model=list[AnalysisResponse])
async def get_case_results(
    case_id: int,
    user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all analysis results for a patient case."""
    result = await db.execute(
        select(AnalysisResult)
        .where(AnalysisResult.case_id == case_id)
        .order_by(AnalysisResult.created_at.desc())
    )
    analyses = result.scalars().all()

    responses = []
    for a in analyses:
        resp = AnalysisResponse(
            id=a.id,
            case_id=a.case_id,
            analysis_type=a.analysis_type,
            llm_report=a.llm_report,
            created_at=a.created_at,
        )
        if a.analysis_type == "classification":
            resp.classification = ClassificationResult(
                prediction=a.prediction or "unknown",
                confidence=a.confidence or 0,
                class_probabilities=a.class_probabilities or {},
                model_used=a.model_used,
                processing_time_ms=a.processing_time_ms or 0,
            )
        responses.append(resp)

    return responses
