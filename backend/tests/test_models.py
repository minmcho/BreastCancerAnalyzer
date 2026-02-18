"""Unit tests for SQLAlchemy ORM models."""

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import User
from backend.app.models.analysis import PatientCase, AnalysisResult, ModelRegistry, TrainingJob
from backend.app.core.security import get_password_hash


class TestUserModel:
    async def test_create_user(self, db_session: AsyncSession):
        user = User(
            email="model_test@example.com",
            hashed_password=get_password_hash("password123"),
            full_name="Model Test User",
            role="user",
        )
        db_session.add(user)
        await db_session.flush()
        await db_session.refresh(user)

        assert user.id >= 1
        assert user.email == "model_test@example.com"
        assert user.role == "user"
        assert user.is_active is True

    async def test_user_default_role(self, db_session: AsyncSession):
        user = User(
            email="default_role@example.com",
            hashed_password="hashed",
            full_name="Default Role",
        )
        db_session.add(user)
        await db_session.flush()
        await db_session.refresh(user)
        assert user.role == "user"


class TestPatientCaseModel:
    async def test_create_patient_case(self, db_session: AsyncSession, test_user: User):
        case = PatientCase(
            patient_id="P-TEST-001",
            user_id=test_user.id,
            age=55,
            gender="female",
            clinical_notes="Test case",
        )
        db_session.add(case)
        await db_session.flush()
        await db_session.refresh(case)

        assert case.id >= 1
        assert case.patient_id == "P-TEST-001"
        assert case.age == 55
        assert case.user_id == test_user.id
        assert case.created_at is not None

    async def test_patient_case_optional_fields(self, db_session: AsyncSession, test_user: User):
        case = PatientCase(patient_id="P-MIN", user_id=test_user.id)
        db_session.add(case)
        await db_session.flush()
        await db_session.refresh(case)

        assert case.age is None
        assert case.gender is None
        assert case.clinical_notes is None


class TestAnalysisResultModel:
    async def test_create_classification_result(self, db_session: AsyncSession, test_user: User):
        case = PatientCase(patient_id="P-CLS", user_id=test_user.id)
        db_session.add(case)
        await db_session.flush()
        await db_session.refresh(case)

        analysis = AnalysisResult(
            case_id=case.id,
            analysis_type="classification",
            model_used="vit_b16",
            prediction="malignant",
            confidence=0.92,
            class_probabilities={"benign": 0.08, "malignant": 0.92},
            processing_time_ms=45.5,
        )
        db_session.add(analysis)
        await db_session.flush()
        await db_session.refresh(analysis)

        assert analysis.id >= 1
        assert analysis.prediction == "malignant"
        assert analysis.confidence == 0.92
        assert analysis.class_probabilities["malignant"] == 0.92

    async def test_create_survival_result(self, db_session: AsyncSession, test_user: User):
        case = PatientCase(patient_id="P-SURV", user_id=test_user.id)
        db_session.add(case)
        await db_session.flush()
        await db_session.refresh(case)

        analysis = AnalysisResult(
            case_id=case.id,
            analysis_type="survival",
            model_used="cox_baseline",
            survival_months=48.5,
            survival_probability=0.78,
            risk_score=0.35,
        )
        db_session.add(analysis)
        await db_session.flush()
        await db_session.refresh(analysis)

        assert analysis.survival_months == 48.5
        assert analysis.survival_probability == 0.78


class TestModelRegistryModel:
    async def test_register_model(self, db_session: AsyncSession):
        model = ModelRegistry(
            model_name="test_vit",
            model_type="classifier",
            version="1.0.0",
            file_path="models/weights/test.pt",
            description="Test model",
        )
        db_session.add(model)
        await db_session.flush()
        await db_session.refresh(model)

        assert model.id >= 1
        assert model.is_active is False
        assert model.model_name == "test_vit"

    async def test_activate_model(self, db_session: AsyncSession):
        model = ModelRegistry(
            model_name="active_model",
            model_type="classifier",
            version="2.0.0",
            file_path="models/weights/v2.pt",
        )
        db_session.add(model)
        await db_session.flush()

        model.is_active = True
        await db_session.flush()
        await db_session.refresh(model)
        assert model.is_active is True


class TestTrainingJobModel:
    async def test_create_training_job(self, db_session: AsyncSession):
        job = TrainingJob(
            job_name="test_training",
            model_type="classifier",
            config={"epochs": 10, "lr": 1e-4},
        )
        db_session.add(job)
        await db_session.flush()
        await db_session.refresh(job)

        assert job.id >= 1
        assert job.status == "pending"
        assert job.config["epochs"] == 10
        assert job.started_at is None
