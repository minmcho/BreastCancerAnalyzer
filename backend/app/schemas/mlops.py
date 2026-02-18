"""MLOps and admin schemas."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel


class TrainingJobCreate(BaseModel):
    job_name: str
    model_type: str  # classifier, segmenter, llm, survival
    config: dict = {}


class TrainingJobResponse(BaseModel):
    id: int
    job_name: str
    model_type: str
    status: str
    config: dict | None
    metrics: dict | None
    mlflow_run_id: str | None
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ModelRegistryCreate(BaseModel):
    model_name: str
    model_type: str
    version: str
    file_path: str
    description: str | None = None


class ModelRegistryResponse(BaseModel):
    id: int
    model_name: str
    model_type: str
    version: str
    file_path: str
    metrics: dict | None
    is_active: bool
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class FineTuneConfig(BaseModel):
    epochs: int = 3
    batch_size: int = 4
    learning_rate: float = 2e-5
    warmup_steps: int = 100
    max_seq_length: int = 2048
    lora_rank: int = 16
    lora_alpha: int = 32
    gradient_accumulation_steps: int = 4
    fp16: bool = True
    use_peft: bool = True


class FineTuneRequest(BaseModel):
    base_model: str  # llama, qwen
    dataset_name: str
    training_config: FineTuneConfig | None = None


class FineTuneResponse(BaseModel):
    job_id: int
    status: str
    message: str


class DatasetInfo(BaseModel):
    name: str
    num_samples: int
    features: list[str]
    description: str | None = None


class DatasetUploadResponse(BaseModel):
    name: str
    num_samples: int
    path: str
    message: str


class SystemMetrics(BaseModel):
    gpu_utilization: float | None
    gpu_memory_used_mb: float | None
    gpu_memory_total_mb: float | None
    cpu_percent: float
    ram_used_mb: float
    ram_total_mb: float
    disk_used_gb: float
    disk_total_gb: float


class DashboardStats(BaseModel):
    total_analyses: int
    total_patients: int
    total_models: int
    active_training_jobs: int
    recent_analyses: list[dict]
    model_performance: dict
    system_metrics: SystemMetrics | None = None
