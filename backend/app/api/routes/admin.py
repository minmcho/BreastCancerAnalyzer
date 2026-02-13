"""Admin API routes for MLOps, model management, and system monitoring."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.security import require_admin
from backend.app.db.database import get_db
from backend.app.models.analysis import (
    AnalysisResult,
    PatientCase,
    ModelRegistry,
    TrainingJob,
)
from backend.app.schemas.mlops import (
    TrainingJobCreate,
    TrainingJobResponse,
    ModelRegistryCreate,
    ModelRegistryResponse,
    FineTuneRequest,
    FineTuneResponse,
    DashboardStats,
    SystemMetrics,
)
from backend.app.services.mlops.finetuner import finetuner
from backend.app.services.mlops.tracker import experiment_tracker
from backend.app.services.mlops.monitor import system_monitor

router = APIRouter(prefix="/admin", tags=["Admin / MLOps"])


# ─── Dashboard ──────────────────────────────────────────────────────

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard(
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get MLOps dashboard statistics."""
    total_analyses = (await db.execute(select(func.count(AnalysisResult.id)))).scalar() or 0
    total_patients = (await db.execute(select(func.count(PatientCase.id)))).scalar() or 0
    total_models = (await db.execute(select(func.count(ModelRegistry.id)))).scalar() or 0
    active_jobs = (
        await db.execute(
            select(func.count(TrainingJob.id)).where(TrainingJob.status == "running")
        )
    ).scalar() or 0

    # Recent analyses
    recent = await db.execute(
        select(AnalysisResult).order_by(AnalysisResult.created_at.desc()).limit(10)
    )
    recent_list = [
        {
            "id": a.id,
            "type": a.analysis_type,
            "model": a.model_used,
            "prediction": a.prediction,
            "confidence": a.confidence,
            "created_at": a.created_at.isoformat(),
        }
        for a in recent.scalars().all()
    ]

    # Model health
    model_health = system_monitor.check_model_health()

    # System metrics
    sys_metrics = system_monitor.get_system_metrics()

    return DashboardStats(
        total_analyses=total_analyses,
        total_patients=total_patients,
        total_models=total_models,
        active_training_jobs=active_jobs,
        recent_analyses=recent_list,
        model_performance=model_health,
        system_metrics=SystemMetrics(**sys_metrics),
    )


# ─── Model Registry ────────────────────────────────────────────────

@router.get("/models", response_model=list[ModelRegistryResponse])
async def list_models(
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all registered models."""
    result = await db.execute(
        select(ModelRegistry).order_by(ModelRegistry.created_at.desc())
    )
    return [ModelRegistryResponse.model_validate(m) for m in result.scalars().all()]


@router.post("/models", response_model=ModelRegistryResponse)
async def register_model(
    data: ModelRegistryCreate,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Register a new model version."""
    model = ModelRegistry(
        model_name=data.model_name,
        model_type=data.model_type,
        version=data.version,
        file_path=data.file_path,
        description=data.description,
    )
    db.add(model)
    await db.flush()
    await db.refresh(model)
    return ModelRegistryResponse.model_validate(model)


@router.post("/models/{model_id}/activate")
async def activate_model(
    model_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Set a model version as the active deployment."""
    model = await db.get(ModelRegistry, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    # Deactivate others of same type
    result = await db.execute(
        select(ModelRegistry).where(
            ModelRegistry.model_type == model.model_type,
            ModelRegistry.is_active == True,
        )
    )
    for m in result.scalars().all():
        m.is_active = False

    model.is_active = True
    return {"message": f"Model {model.model_name} v{model.version} activated"}


# ─── Training Jobs ──────────────────────────────────────────────────

@router.get("/training-jobs", response_model=list[TrainingJobResponse])
async def list_training_jobs(
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all training/fine-tuning jobs."""
    result = await db.execute(
        select(TrainingJob).order_by(TrainingJob.created_at.desc())
    )
    return [TrainingJobResponse.model_validate(j) for j in result.scalars().all()]


@router.post("/training-jobs", response_model=TrainingJobResponse)
async def create_training_job(
    data: TrainingJobCreate,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Create a new training job record."""
    job = TrainingJob(
        job_name=data.job_name,
        model_type=data.model_type,
        config=data.config,
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)
    return TrainingJobResponse.model_validate(job)


@router.post("/finetune", response_model=FineTuneResponse)
async def start_finetune(
    data: FineTuneRequest,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Start a model fine-tuning job using PEFT/LoRA."""
    job = TrainingJob(
        job_name=f"finetune_{data.base_model}_{data.dataset_name}",
        model_type=data.base_model,
        config=data.training_config.model_dump() if data.training_config else {},
        status="running",
    )
    db.add(job)
    await db.flush()
    await db.refresh(job)

    config = data.training_config.model_dump() if data.training_config else {}
    result = await finetuner.start_finetune(
        job_id=job.id,
        base_model=data.base_model,
        dataset_name=data.dataset_name,
        config=config,
    )

    return FineTuneResponse(
        job_id=job.id,
        status=result["status"],
        message=result["message"],
    )


@router.get("/training-jobs/{job_id}/status")
async def get_training_status(
    job_id: int,
    admin: dict = Depends(require_admin),
):
    """Get real-time status of a training job."""
    status = finetuner.get_job_status(job_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Job not found or not tracked")
    return status


# ─── Experiments ────────────────────────────────────────────────────

@router.get("/experiments")
async def list_experiments(
    limit: int = 20,
    admin: dict = Depends(require_admin),
):
    """List recent MLflow experiment runs."""
    return experiment_tracker.get_experiment_history(limit=limit)


@router.get("/experiments/best")
async def get_best_model(
    metric: str = "accuracy",
    admin: dict = Depends(require_admin),
):
    """Find the best model run by a specified metric."""
    result = experiment_tracker.get_best_model(metric=metric)
    if result is None:
        return {"message": "No experiments found"}
    return result


# ─── System Monitoring ──────────────────────────────────────────────

@router.get("/system/metrics")
async def get_system_metrics(admin: dict = Depends(require_admin)):
    """Get current system resource metrics (CPU, GPU, RAM, disk)."""
    return system_monitor.get_system_metrics()


@router.get("/system/health")
async def get_model_health(admin: dict = Depends(require_admin)):
    """Check health status of all loaded AI models."""
    return system_monitor.check_model_health()
