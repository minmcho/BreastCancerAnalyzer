"""Celery application for background task processing.

Handles long-running tasks like model fine-tuning, batch analysis,
and dataset preprocessing asynchronously.
"""

from celery import Celery

from backend.app.core.config import settings

celery_app = Celery(
    "breast_cancer_analyzer",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=7200,  # 2 hours max per task
    worker_prefetch_multiplier=1,
)


@celery_app.task(bind=True, name="tasks.finetune_model")
def finetune_model_task(self, job_id: int, base_model: str, dataset_name: str, config: dict):
    """Background task for model fine-tuning."""
    import asyncio
    from backend.app.services.mlops.finetuner import finetuner

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        result = loop.run_until_complete(
            finetuner.start_finetune(job_id, base_model, dataset_name, config)
        )
        return result
    finally:
        loop.close()


@celery_app.task(bind=True, name="tasks.batch_classify")
def batch_classify_task(self, image_paths: list[str], case_id: int):
    """Background task for batch image classification."""
    import asyncio
    from backend.app.services.ai.classifier import classifier

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    results = []
    try:
        for i, path in enumerate(image_paths):
            result = loop.run_until_complete(classifier.classify_image(path))
            results.append(result)
            self.update_state(
                state="PROGRESS",
                meta={"current": i + 1, "total": len(image_paths)},
            )
        return results
    finally:
        loop.close()
