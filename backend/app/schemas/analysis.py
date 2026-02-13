"""Analysis request/response schemas."""

from datetime import datetime
from pydantic import BaseModel


class PatientCaseCreate(BaseModel):
    patient_id: str
    age: int | None = None
    gender: str | None = None
    clinical_notes: str | None = None


class PatientCaseResponse(BaseModel):
    id: int
    patient_id: str
    age: int | None
    gender: str | None
    clinical_notes: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ClassificationRequest(BaseModel):
    case_id: int
    model_preference: str = "ensemble"  # qwen, llama, ensemble
    include_segmentation: bool = True
    include_survival: bool = False


class ClassificationResult(BaseModel):
    prediction: str  # benign, malignant
    confidence: float
    class_probabilities: dict[str, float]
    model_used: str
    processing_time_ms: float


class SegmentationResult(BaseModel):
    mask_url: str
    tumor_area_px: float
    overlay_url: str
    model_used: str = "sam3"


class SurvivalRequest(BaseModel):
    case_id: int
    tumor_size_cm: float | None = None
    tumor_grade: int | None = None  # 1, 2, 3
    lymph_nodes_positive: int | None = None
    er_status: bool | None = None
    pr_status: bool | None = None
    her2_status: bool | None = None
    age: int | None = None
    stage: str | None = None  # I, II, III, IV


class SurvivalResult(BaseModel):
    survival_months_median: float
    survival_probability_1yr: float
    survival_probability_3yr: float
    survival_probability_5yr: float
    risk_group: str  # low, medium, high
    risk_score: float
    survival_curve: list[dict[str, float]]  # [{month: X, probability: Y}, ...]
    factors_analysis: dict[str, str]


class AnalysisResponse(BaseModel):
    id: int
    case_id: int
    analysis_type: str
    classification: ClassificationResult | None = None
    segmentation: SegmentationResult | None = None
    survival: SurvivalResult | None = None
    llm_report: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LLMReportRequest(BaseModel):
    case_id: int
    analysis_ids: list[int] = []
    report_type: str = "comprehensive"  # comprehensive, summary, clinical
    model: str = "llama"  # llama, qwen


class LLMReportResponse(BaseModel):
    report: str
    model_used: str
    tokens_used: int
