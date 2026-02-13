"""Analysis and prediction database models."""

from datetime import datetime, timezone

from sqlalchemy import String, Float, Integer, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base


class PatientCase(Base):
    __tablename__ = "patient_cases"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[str] = mapped_column(String(100), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(20), nullable=True)
    clinical_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    analyses: Mapped[list["AnalysisResult"]] = relationship(back_populates="patient_case")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    case_id: Mapped[int] = mapped_column(ForeignKey("patient_cases.id"), nullable=False)
    analysis_type: Mapped[str] = mapped_column(String(50))  # classification, segmentation, survival
    model_used: Mapped[str] = mapped_column(String(100))  # llama, qwen, sam3, ensemble
    model_version: Mapped[str] = mapped_column(String(50), default="v1.0")

    # Classification results
    prediction: Mapped[str | None] = mapped_column(String(50), nullable=True)  # benign, malignant
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    class_probabilities: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Survival analysis results
    survival_months: Mapped[float | None] = mapped_column(Float, nullable=True)
    survival_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Segmentation results
    segmentation_mask_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    tumor_area_px: Mapped[float | None] = mapped_column(Float, nullable=True)

    # LLM report
    llm_report: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Image paths
    input_image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    output_image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Metadata
    processing_time_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    result_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    patient_case: Mapped["PatientCase"] = relationship(back_populates="analyses")


class ModelRegistry(Base):
    """Track deployed models and their versions."""
    __tablename__ = "model_registry"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    model_name: Mapped[str] = mapped_column(String(100), index=True)
    model_type: Mapped[str] = mapped_column(String(50))  # classifier, segmenter, llm, survival
    version: Mapped[str] = mapped_column(String(50))
    file_path: Mapped[str] = mapped_column(String(500))
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class TrainingJob(Base):
    """Track fine-tuning / training jobs."""
    __tablename__ = "training_jobs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_name: Mapped[str] = mapped_column(String(200))
    model_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50), default="pending")  # pending, running, completed, failed
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    mlflow_run_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
