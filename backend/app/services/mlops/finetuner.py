"""Model fine-tuning service using PEFT/LoRA for LLaMA and Qwen models.

Supports LoRA-based fine-tuning for adapting foundation models
to breast cancer-specific tasks with minimal compute requirements.
"""

import asyncio
from datetime import datetime, timezone
from pathlib import Path

import torch
from loguru import logger

from backend.app.core.config import settings
from backend.app.services.mlops.tracker import experiment_tracker


class ModelFineTuner:
    """Fine-tune LLaMA and Qwen models with PEFT/LoRA for breast cancer tasks."""

    def __init__(self):
        self.active_jobs: dict[int, dict] = {}

    async def start_finetune(
        self,
        job_id: int,
        base_model: str,
        dataset_name: str,
        config: dict,
    ) -> dict:
        """Launch a fine-tuning job in the background.

        Args:
            job_id: Database job ID for tracking.
            base_model: 'llama' or 'qwen'.
            dataset_name: Name/path of the training dataset.
            config: Training hyperparameters.
        """
        self.active_jobs[job_id] = {
            "status": "starting",
            "started_at": datetime.now(timezone.utc),
        }

        # Run training in background thread to avoid blocking
        loop = asyncio.get_event_loop()
        loop.run_in_executor(
            None, self._run_training, job_id, base_model, dataset_name, config
        )

        return {"job_id": job_id, "status": "running", "message": "Fine-tuning started"}

    def _run_training(
        self, job_id: int, base_model: str, dataset_name: str, config: dict
    ):
        """Execute the fine-tuning training loop."""
        try:
            self.active_jobs[job_id]["status"] = "running"

            # Start experiment tracking
            run_id = experiment_tracker.start_run(
                run_name=f"finetune_{base_model}_{job_id}",
                tags={"model": base_model, "type": "finetune"},
            )
            experiment_tracker.log_params(config)

            if base_model == "llama":
                metrics = self._finetune_llama(job_id, dataset_name, config)
            elif base_model == "qwen":
                metrics = self._finetune_qwen(job_id, dataset_name, config)
            else:
                raise ValueError(f"Unsupported model: {base_model}")

            experiment_tracker.log_metrics(metrics)
            experiment_tracker.end_run("FINISHED")

            self.active_jobs[job_id].update({
                "status": "completed",
                "metrics": metrics,
                "mlflow_run_id": run_id,
                "completed_at": datetime.now(timezone.utc),
            })

        except Exception as e:
            logger.error(f"Fine-tuning job {job_id} failed: {e}")
            experiment_tracker.end_run("FAILED")
            self.active_jobs[job_id].update({
                "status": "failed",
                "error": str(e),
                "completed_at": datetime.now(timezone.utc),
            })

    def _finetune_llama(self, job_id: int, dataset_name: str, config: dict) -> dict:
        """Fine-tune LLaMA model with LoRA adapters."""
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            TrainingArguments,
            Trainer,
        )
        from peft import LoraConfig, get_peft_model, TaskType
        from datasets import load_dataset

        logger.info(f"Starting LLaMA fine-tuning for job {job_id}")

        model_id = "meta-llama/Llama-3.2-8B-Instruct"
        tokenizer = AutoTokenizer.from_pretrained(
            model_id, token=settings.HF_TOKEN or None
        )
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            device_map="auto",
            token=settings.HF_TOKEN or None,
        )

        # LoRA configuration
        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=config.get("lora_rank", 16),
            lora_alpha=config.get("lora_alpha", 32),
            lora_dropout=0.05,
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        )
        model = get_peft_model(model, lora_config)

        # Load dataset
        try:
            dataset = load_dataset(dataset_name)
        except Exception:
            dataset = load_dataset("json", data_files=dataset_name)

        train_data = dataset["train"] if "train" in dataset else dataset

        # Tokenize
        def tokenize_fn(examples):
            return tokenizer(
                examples.get("text", examples.get("instruction", "")),
                truncation=True,
                max_length=config.get("max_seq_length", 2048),
                padding="max_length",
            )

        tokenized = train_data.map(tokenize_fn, batched=True)

        output_dir = Path(settings.MODEL_DIR) / f"llama_lora_{job_id}"
        output_dir.mkdir(parents=True, exist_ok=True)

        training_args = TrainingArguments(
            output_dir=str(output_dir),
            num_train_epochs=config.get("epochs", 3),
            per_device_train_batch_size=config.get("batch_size", 4),
            gradient_accumulation_steps=config.get("gradient_accumulation_steps", 4),
            learning_rate=config.get("learning_rate", 2e-5),
            warmup_steps=config.get("warmup_steps", 100),
            fp16=config.get("fp16", True),
            logging_steps=10,
            save_steps=500,
            save_total_limit=2,
            report_to=["mlflow"] if experiment_tracker._mlflow_available else [],
        )

        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=tokenized,
        )

        train_result = trainer.train()
        trainer.save_model(str(output_dir / "final"))

        metrics = {
            "train_loss": train_result.training_loss,
            "train_samples": len(tokenized),
            "epochs": config.get("epochs", 3),
        }

        logger.info(f"LLaMA fine-tuning complete for job {job_id}: {metrics}")
        return metrics

    def _finetune_qwen(self, job_id: int, dataset_name: str, config: dict) -> dict:
        """Fine-tune Qwen model with LoRA adapters."""
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            TrainingArguments,
            Trainer,
        )
        from peft import LoraConfig, get_peft_model, TaskType
        from datasets import load_dataset

        logger.info(f"Starting Qwen fine-tuning for job {job_id}")

        model_id = "Qwen/Qwen2.5-7B-Instruct"
        tokenizer = AutoTokenizer.from_pretrained(
            model_id, trust_remote_code=True, token=settings.HF_TOKEN or None
        )
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            token=settings.HF_TOKEN or None,
        )

        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=config.get("lora_rank", 16),
            lora_alpha=config.get("lora_alpha", 32),
            lora_dropout=0.05,
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        )
        model = get_peft_model(model, lora_config)

        try:
            dataset = load_dataset(dataset_name)
        except Exception:
            dataset = load_dataset("json", data_files=dataset_name)

        train_data = dataset["train"] if "train" in dataset else dataset

        def tokenize_fn(examples):
            return tokenizer(
                examples.get("text", examples.get("instruction", "")),
                truncation=True,
                max_length=config.get("max_seq_length", 2048),
                padding="max_length",
            )

        tokenized = train_data.map(tokenize_fn, batched=True)

        output_dir = Path(settings.MODEL_DIR) / f"qwen_lora_{job_id}"
        output_dir.mkdir(parents=True, exist_ok=True)

        training_args = TrainingArguments(
            output_dir=str(output_dir),
            num_train_epochs=config.get("epochs", 3),
            per_device_train_batch_size=config.get("batch_size", 4),
            gradient_accumulation_steps=config.get("gradient_accumulation_steps", 4),
            learning_rate=config.get("learning_rate", 2e-5),
            warmup_steps=config.get("warmup_steps", 100),
            fp16=config.get("fp16", True),
            logging_steps=10,
            save_steps=500,
            save_total_limit=2,
            report_to=["mlflow"] if experiment_tracker._mlflow_available else [],
        )

        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=tokenized,
        )

        train_result = trainer.train()
        trainer.save_model(str(output_dir / "final"))

        metrics = {
            "train_loss": train_result.training_loss,
            "train_samples": len(tokenized),
            "epochs": config.get("epochs", 3),
        }

        logger.info(f"Qwen fine-tuning complete for job {job_id}: {metrics}")
        return metrics

    def get_job_status(self, job_id: int) -> dict | None:
        """Get the current status of a fine-tuning job."""
        return self.active_jobs.get(job_id)

    def list_active_jobs(self) -> list[dict]:
        """List all tracked fine-tuning jobs."""
        return [
            {"job_id": jid, **info} for jid, info in self.active_jobs.items()
        ]


# Singleton
finetuner = ModelFineTuner()
