"""MLOps tracking and experiment management using MLflow and W&B.

Provides unified interface for experiment tracking, model versioning,
and performance monitoring across training and inference.
"""

import os
from datetime import datetime, timezone

from loguru import logger

from backend.app.core.config import settings


class ExperimentTracker:
    """Unified experiment tracking with MLflow and Weights & Biases."""

    def __init__(self):
        self.mlflow_client = None
        self.wandb_run = None
        self._mlflow_available = False
        self._wandb_available = False

    async def initialize(self):
        """Initialize tracking backends."""
        # MLflow
        try:
            import mlflow

            mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
            mlflow.set_experiment(settings.MLFLOW_EXPERIMENT_NAME)
            self.mlflow_client = mlflow.tracking.MlflowClient(settings.MLFLOW_TRACKING_URI)
            self._mlflow_available = True
            logger.info(f"MLflow tracking initialized: {settings.MLFLOW_TRACKING_URI}")
        except Exception as e:
            logger.warning(f"MLflow not available: {e}")

        # Weights & Biases
        if settings.WANDB_API_KEY:
            try:
                import wandb

                os.environ["WANDB_API_KEY"] = settings.WANDB_API_KEY
                self._wandb_available = True
                logger.info("W&B tracking available")
            except ImportError:
                logger.warning("wandb not installed")

    def start_run(self, run_name: str, tags: dict | None = None) -> str | None:
        """Start a new tracking run. Returns run ID."""
        run_id = None

        if self._mlflow_available:
            import mlflow

            run = mlflow.start_run(run_name=run_name, tags=tags or {})
            run_id = run.info.run_id
            logger.info(f"MLflow run started: {run_id}")

        if self._wandb_available:
            import wandb

            self.wandb_run = wandb.init(
                project=settings.WANDB_PROJECT,
                name=run_name,
                tags=list((tags or {}).values()),
                reinit=True,
            )

        return run_id

    def log_params(self, params: dict):
        """Log hyperparameters."""
        if self._mlflow_available:
            import mlflow
            mlflow.log_params(params)

        if self.wandb_run:
            self.wandb_run.config.update(params)

    def log_metrics(self, metrics: dict, step: int | None = None):
        """Log metrics for the current run."""
        if self._mlflow_available:
            import mlflow
            mlflow.log_metrics(metrics, step=step)

        if self.wandb_run:
            log_data = {**metrics}
            if step is not None:
                log_data["step"] = step
            self.wandb_run.log(log_data)

    def log_model(self, model_path: str, model_name: str):
        """Log a model artifact."""
        if self._mlflow_available:
            import mlflow
            mlflow.log_artifact(model_path)
            logger.info(f"Model artifact logged: {model_name}")

    def end_run(self, status: str = "FINISHED"):
        """End the current tracking run."""
        if self._mlflow_available:
            import mlflow
            mlflow.end_run(status=status)

        if self.wandb_run:
            self.wandb_run.finish()
            self.wandb_run = None

    def get_experiment_history(self, limit: int = 20) -> list[dict]:
        """Retrieve recent experiment runs."""
        if not self._mlflow_available:
            return []

        import mlflow

        experiment = mlflow.get_experiment_by_name(settings.MLFLOW_EXPERIMENT_NAME)
        if experiment is None:
            return []

        runs = self.mlflow_client.search_runs(
            experiment_ids=[experiment.experiment_id],
            max_results=limit,
            order_by=["start_time DESC"],
        )

        return [
            {
                "run_id": run.info.run_id,
                "run_name": run.info.run_name,
                "status": run.info.status,
                "start_time": run.info.start_time,
                "end_time": run.info.end_time,
                "metrics": run.data.metrics,
                "params": run.data.params,
                "tags": run.data.tags,
            }
            for run in runs
        ]

    def get_best_model(self, metric: str = "accuracy") -> dict | None:
        """Find the best model run by a given metric."""
        if not self._mlflow_available:
            return None

        import mlflow

        experiment = mlflow.get_experiment_by_name(settings.MLFLOW_EXPERIMENT_NAME)
        if experiment is None:
            return None

        runs = self.mlflow_client.search_runs(
            experiment_ids=[experiment.experiment_id],
            filter_string=f"metrics.{metric} > 0",
            order_by=[f"metrics.{metric} DESC"],
            max_results=1,
        )

        if not runs:
            return None

        run = runs[0]
        return {
            "run_id": run.info.run_id,
            "metrics": run.data.metrics,
            "params": run.data.params,
        }


# Singleton
experiment_tracker = ExperimentTracker()
