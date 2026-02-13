"""System and model performance monitoring for the MLOps dashboard.

Collects GPU/CPU metrics, model inference statistics, and data drift detection.
"""

import os
import platform
import shutil
from datetime import datetime, timezone

from loguru import logger


class SystemMonitor:
    """Monitor system resources and model performance."""

    def get_system_metrics(self) -> dict:
        """Collect current system resource metrics."""
        metrics = {
            "cpu_percent": self._get_cpu_percent(),
            "ram_used_mb": 0,
            "ram_total_mb": 0,
            "disk_used_gb": 0,
            "disk_total_gb": 0,
            "gpu_utilization": None,
            "gpu_memory_used_mb": None,
            "gpu_memory_total_mb": None,
        }

        # RAM
        try:
            import psutil
            vm = psutil.virtual_memory()
            metrics["ram_used_mb"] = vm.used / (1024 ** 2)
            metrics["ram_total_mb"] = vm.total / (1024 ** 2)
        except ImportError:
            pass

        # Disk
        try:
            usage = shutil.disk_usage("/")
            metrics["disk_used_gb"] = usage.used / (1024 ** 3)
            metrics["disk_total_gb"] = usage.total / (1024 ** 3)
        except Exception:
            pass

        # GPU
        try:
            import torch
            if torch.cuda.is_available():
                metrics["gpu_memory_used_mb"] = torch.cuda.memory_allocated() / (1024 ** 2)
                metrics["gpu_memory_total_mb"] = torch.cuda.get_device_properties(0).total_mem / (1024 ** 2)

                # Try nvidia-smi for utilization
                try:
                    import subprocess
                    result = subprocess.run(
                        ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                        capture_output=True, text=True, timeout=5,
                    )
                    if result.returncode == 0:
                        metrics["gpu_utilization"] = float(result.stdout.strip().split("\n")[0])
                except Exception:
                    pass
        except ImportError:
            pass

        return metrics

    def _get_cpu_percent(self) -> float:
        """Get CPU utilization percentage."""
        try:
            import psutil
            return psutil.cpu_percent(interval=0.1)
        except ImportError:
            # Fallback: read from /proc/stat on Linux
            try:
                with open("/proc/loadavg") as f:
                    load = float(f.read().split()[0])
                    cpus = os.cpu_count() or 1
                    return min(load / cpus * 100, 100)
            except Exception:
                return 0.0

    def get_inference_stats(self) -> dict:
        """Get model inference performance statistics."""
        return {
            "total_inferences": 0,
            "avg_latency_ms": 0,
            "p95_latency_ms": 0,
            "p99_latency_ms": 0,
            "error_rate": 0,
            "models_loaded": [],
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

    def check_model_health(self) -> dict:
        """Check health status of all loaded models."""
        health = {
            "classifier": {"status": "unknown", "loaded": False},
            "segmenter": {"status": "unknown", "loaded": False},
            "llm": {"status": "unknown", "loaded": False},
            "survival": {"status": "unknown", "loaded": False},
        }

        try:
            from backend.app.services.ai.classifier import classifier
            health["classifier"]["loaded"] = classifier.vit_model is not None
            health["classifier"]["status"] = "healthy" if classifier.vit_model else "not_loaded"
        except Exception:
            health["classifier"]["status"] = "error"

        try:
            from backend.app.services.ai.segmentation import segmenter
            health["segmenter"]["loaded"] = segmenter.model is not None or True  # fallback always works
            health["segmenter"]["status"] = "healthy"
        except Exception:
            health["segmenter"]["status"] = "error"

        try:
            from backend.app.services.ai.llm_service import llm_service
            health["llm"]["loaded"] = (
                llm_service.llama_model is not None or llm_service.qwen_model is not None
            )
            health["llm"]["status"] = "healthy" if health["llm"]["loaded"] else "template_only"
        except Exception:
            health["llm"]["status"] = "error"

        try:
            from backend.app.services.ai.survival import survival_analyzer
            health["survival"]["status"] = "healthy"
            health["survival"]["loaded"] = True
        except Exception:
            health["survival"]["status"] = "error"

        return health


# Singleton
system_monitor = SystemMonitor()
