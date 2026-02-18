"""Unit tests for Pydantic schemas validation."""

import pytest
from pydantic import ValidationError

from backend.app.schemas.auth import UserCreate, LoginRequest
from backend.app.schemas.analysis import (
    PatientCaseCreate,
    SurvivalRequest,
    LLMReportRequest,
)
from backend.app.schemas.mlops import (
    TrainingJobCreate,
    ModelRegistryCreate,
    FineTuneConfig,
)


class TestAuthSchemas:
    def test_user_create_valid(self):
        user = UserCreate(
            email="test@example.com",
            password="securepass123",
            full_name="Test User",
        )
        assert user.email == "test@example.com"
        assert user.role == "user"

    def test_user_create_minimal(self):
        user = UserCreate(email="min@test.com", password="pass123")
        assert user.full_name is None or user.full_name == ""  # depends on schema default
        assert user.role == "user"

    def test_login_request(self):
        login = LoginRequest(email="user@test.com", password="pass")
        assert login.email == "user@test.com"


class TestAnalysisSchemas:
    def test_patient_case_create(self):
        case = PatientCaseCreate(patient_id="P-001", age=55, gender="female")
        assert case.patient_id == "P-001"
        assert case.age == 55

    def test_patient_case_minimal(self):
        case = PatientCaseCreate(patient_id="P-MIN")
        assert case.age is None
        assert case.gender is None

    def test_survival_request(self):
        req = SurvivalRequest(
            case_id=1,
            age=55,
            tumor_size_cm=2.5,
            tumor_grade=2,
            lymph_nodes_positive=1,
            er_status=True,
            pr_status=True,
            her2_status=False,
            stage="II",
        )
        assert req.case_id == 1
        assert req.tumor_size_cm == 2.5

    def test_llm_report_request(self):
        req = LLMReportRequest(case_id=1, report_type="summary", model="llama")
        assert req.case_id == 1
        assert req.model == "llama"


class TestMLOpsSchemas:
    def test_training_job_create(self):
        job = TrainingJobCreate(
            job_name="test_job",
            model_type="classifier",
            config={"epochs": 10},
        )
        assert job.job_name == "test_job"

    def test_model_registry_create(self):
        model = ModelRegistryCreate(
            model_name="vit_v1",
            model_type="classifier",
            version="1.0.0",
            file_path="models/weights/v1.pt",
        )
        assert model.model_name == "vit_v1"

    def test_finetune_config(self):
        config = FineTuneConfig(
            epochs=5,
            batch_size=4,
            learning_rate=2e-5,
            lora_rank=16,
        )
        assert config.epochs == 5
        assert config.lora_rank == 16
