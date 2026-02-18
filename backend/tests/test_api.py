"""API integration tests for the Breast Cancer Analyzer.

Uses conftest.py fixtures for database setup and authentication.
"""

import pytest
from httpx import AsyncClient


# ─── Root & health ──────────────────────────────────────────────────


class TestRootEndpoints:
    async def test_root(self, client: AsyncClient):
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Breast Cancer Analyzer API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"

    async def test_health(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    async def test_docs_available(self, client: AsyncClient):
        response = await client.get("/docs")
        assert response.status_code == 200

    async def test_redoc_available(self, client: AsyncClient):
        response = await client.get("/redoc")
        assert response.status_code == 200


# ─── Authentication ─────────────────────────────────────────────────


class TestAuth:
    async def test_register_new_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "securepassword123",
                "full_name": "New User",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["access_token"]
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "newuser@example.com"
        assert data["user"]["role"] == "user"

    async def test_register_duplicate_email(self, client: AsyncClient, test_user):
        response = await client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "anypassword",
                "full_name": "Duplicate",
            },
        )
        assert response.status_code == 409

    async def test_login_valid(self, client: AsyncClient, test_user):
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": test_user.email, "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["access_token"]
        assert data["user"]["email"] == test_user.email

    async def test_login_wrong_password(self, client: AsyncClient, test_user):
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": test_user.email, "password": "wrongpassword"},
        )
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@example.com", "password": "test"},
        )
        assert response.status_code == 401


# ─── Authorization ──────────────────────────────────────────────────


class TestAuthorization:
    async def test_patients_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/analysis/patients")
        assert response.status_code in (401, 403)

    async def test_admin_requires_admin_role(self, client: AsyncClient, auth_headers):
        response = await client.get(
            "/api/v1/admin/dashboard", headers=auth_headers
        )
        assert response.status_code == 403

    async def test_admin_access_with_admin_role(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/dashboard", headers=admin_headers
        )
        assert response.status_code == 200


# ─── Patient Cases ──────────────────────────────────────────────────


class TestPatientCases:
    async def test_create_patient(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/analysis/patients",
            json={
                "patient_id": "P-001",
                "age": 55,
                "gender": "female",
                "clinical_notes": "Routine screening",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["patient_id"] == "P-001"
        assert data["age"] == 55
        assert data["id"] >= 1

    async def test_list_patients(self, client: AsyncClient, auth_headers):
        # Create two patients
        await client.post(
            "/api/v1/analysis/patients",
            json={"patient_id": "P-A"},
            headers=auth_headers,
        )
        await client.post(
            "/api/v1/analysis/patients",
            json={"patient_id": "P-B"},
            headers=auth_headers,
        )

        response = await client.get(
            "/api/v1/analysis/patients", headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2

    async def test_create_patient_minimal(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/analysis/patients",
            json={"patient_id": "P-MIN"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["age"] is None
        assert data["gender"] is None


# ─── Survival Prediction ────────────────────────────────────────────


class TestSurvival:
    async def test_predict_survival(self, client: AsyncClient, auth_headers):
        # Create patient first
        case_resp = await client.post(
            "/api/v1/analysis/patients",
            json={"patient_id": "P-SURV"},
            headers=auth_headers,
        )
        case_id = case_resp.json()["id"]

        response = await client.post(
            "/api/v1/analysis/survival",
            json={
                "case_id": case_id,
                "age": 55,
                "tumor_size_cm": 2.5,
                "tumor_grade": 2,
                "lymph_nodes_positive": 1,
                "er_status": True,
                "pr_status": True,
                "her2_status": False,
                "stage": "II",
            },
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "survival_months_median" in data
        assert "survival_probability_1yr" in data
        assert "survival_probability_3yr" in data
        assert "survival_probability_5yr" in data
        assert "risk_group" in data
        assert data["risk_group"] in ("low", "medium", "high")
        assert "survival_curve" in data
        assert len(data["survival_curve"]) > 0
        assert "factors_analysis" in data

    async def test_predict_survival_invalid_case(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/analysis/survival",
            json={"case_id": 99999, "stage": "II"},
            headers=auth_headers,
        )
        assert response.status_code == 404


# ─── Report Generation ──────────────────────────────────────────────


class TestReports:
    async def test_generate_report(self, client: AsyncClient, auth_headers):
        case_resp = await client.post(
            "/api/v1/analysis/patients",
            json={"patient_id": "P-RPT", "age": 60},
            headers=auth_headers,
        )
        case_id = case_resp.json()["id"]

        response = await client.post(
            "/api/v1/analysis/report",
            json={"case_id": case_id, "report_type": "summary", "model": "llama"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "report" in data
        assert "model_used" in data
        assert "tokens_used" in data

    async def test_report_invalid_case(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/v1/analysis/report",
            json={"case_id": 99999},
            headers=auth_headers,
        )
        assert response.status_code == 404


# ─── Admin Endpoints ────────────────────────────────────────────────


class TestAdmin:
    async def test_dashboard(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/dashboard", headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_analyses" in data
        assert "total_patients" in data
        assert "total_models" in data
        assert "system_metrics" in data

    async def test_list_models_empty(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/models", headers=admin_headers
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    async def test_register_model(self, client: AsyncClient, admin_headers):
        response = await client.post(
            "/api/v1/admin/models",
            json={
                "model_name": "test_vit_v1",
                "model_type": "classifier",
                "version": "1.0.0",
                "file_path": "models/weights/test.pt",
                "description": "Test model",
            },
            headers=admin_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["model_name"] == "test_vit_v1"
        assert data["is_active"] is False

    async def test_activate_model(self, client: AsyncClient, admin_headers):
        # Register first
        reg = await client.post(
            "/api/v1/admin/models",
            json={
                "model_name": "vit_v2",
                "model_type": "classifier",
                "version": "2.0.0",
                "file_path": "models/weights/v2.pt",
            },
            headers=admin_headers,
        )
        model_id = reg.json()["id"]

        response = await client.post(
            f"/api/v1/admin/models/{model_id}/activate",
            headers=admin_headers,
        )
        assert response.status_code == 200

    async def test_list_training_jobs(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/training-jobs", headers=admin_headers
        )
        assert response.status_code == 200

    async def test_create_training_job(self, client: AsyncClient, admin_headers):
        response = await client.post(
            "/api/v1/admin/training-jobs",
            json={
                "job_name": "test_training",
                "model_type": "classifier",
                "config": {"epochs": 5, "lr": 1e-4},
            },
            headers=admin_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["job_name"] == "test_training"
        assert data["status"] == "pending"

    async def test_system_metrics(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/system/metrics", headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "cpu_percent" in data
        assert "ram_used_mb" in data

    async def test_model_health(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/system/health", headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "classifier" in data
        assert "segmenter" in data
        assert "survival" in data

    async def test_experiments_empty(self, client: AsyncClient, admin_headers):
        response = await client.get(
            "/api/v1/admin/experiments", headers=admin_headers
        )
        assert response.status_code == 200
