"""Unit tests for AI service modules."""

import pytest
from unittest.mock import patch, MagicMock

from backend.app.services.ai.survival import SurvivalAnalyzer
from backend.app.services.mlops.monitor import SystemMonitor


class TestSurvivalAnalyzer:
    """Test survival prediction with baseline estimations (no fitted model)."""

    @pytest.fixture
    def analyzer(self):
        return SurvivalAnalyzer()

    async def test_predict_survival_basic(self, analyzer):
        result = await analyzer.predict_survival(
            age=55,
            tumor_size_cm=2.0,
            tumor_grade=2,
            lymph_nodes_positive=0,
            er_status=True,
            pr_status=True,
            her2_status=False,
            stage="II",
        )

        assert "survival_months_median" in result
        assert "survival_probability_1yr" in result
        assert "survival_probability_3yr" in result
        assert "survival_probability_5yr" in result
        assert "risk_group" in result
        assert "survival_curve" in result
        assert "factors_analysis" in result

        assert result["risk_group"] in ("low", "medium", "high")
        assert 0 <= result["survival_probability_1yr"] <= 1
        assert 0 <= result["survival_probability_5yr"] <= 1
        assert len(result["survival_curve"]) > 0

    async def test_predict_high_risk(self, analyzer):
        result = await analyzer.predict_survival(
            age=75,
            tumor_size_cm=5.0,
            tumor_grade=3,
            lymph_nodes_positive=10,
            er_status=False,
            pr_status=False,
            her2_status=True,
            stage="IV",
        )
        # High risk should have lower survival probabilities
        assert result["survival_probability_5yr"] < 0.8

    async def test_predict_low_risk(self, analyzer):
        result = await analyzer.predict_survival(
            age=40,
            tumor_size_cm=0.5,
            tumor_grade=1,
            lymph_nodes_positive=0,
            er_status=True,
            pr_status=True,
            her2_status=False,
            stage="I",
        )
        # Low risk should have higher survival probabilities
        assert result["survival_probability_1yr"] > 0.5

    async def test_survival_curve_is_decreasing(self, analyzer):
        result = await analyzer.predict_survival(
            age=55,
            tumor_size_cm=2.0,
            tumor_grade=2,
            lymph_nodes_positive=1,
            er_status=True,
            pr_status=True,
            her2_status=False,
            stage="II",
        )
        curve = result["survival_curve"]
        probs = [p["probability"] for p in curve]
        # Survival curve should generally be non-increasing
        for i in range(1, len(probs)):
            assert probs[i] <= probs[i - 1] + 0.01  # small tolerance


class TestSystemMonitor:
    """Test system monitoring functions."""

    def test_get_system_metrics(self):
        monitor = SystemMonitor()
        metrics = monitor.get_system_metrics()

        assert "cpu_percent" in metrics
        assert "ram_used_mb" in metrics
        assert "ram_total_mb" in metrics
        assert "disk_used_gb" in metrics
        assert "disk_total_gb" in metrics

        assert isinstance(metrics["cpu_percent"], (int, float))
        assert metrics["ram_total_mb"] > 0

    def test_check_model_health(self):
        monitor = SystemMonitor()
        health = monitor.check_model_health()

        assert "classifier" in health
        assert "segmenter" in health
        assert "survival" in health

        for model_name, status in health.items():
            assert "status" in status
            assert "loaded" in status
