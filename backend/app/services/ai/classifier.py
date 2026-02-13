"""Breast cancer image classification using fine-tuned vision models.

Supports Qwen2.5-VL for visual understanding and a custom CNN/ViT classifier.
"""

import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
from loguru import logger

from backend.app.core.config import settings


class BreastCancerClassifier:
    """Hybrid classifier combining a fine-tuned ViT model with Qwen2.5-VL."""

    CLASSES = ["benign", "malignant"]

    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.vit_model: nn.Module | None = None
        self.qwen_model = None
        self.qwen_processor = None
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

    async def load_vit_model(self):
        """Load the fine-tuned Vision Transformer classifier."""
        model_path = Path(settings.CLASSIFICATION_MODEL_PATH)

        if model_path.exists():
            logger.info(f"Loading ViT classifier from {model_path}")
            self.vit_model = models.vit_b_16(weights=None)
            self.vit_model.heads = nn.Sequential(
                nn.Linear(self.vit_model.heads[0].in_features, 256),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(256, len(self.CLASSES)),
            )
            state_dict = torch.load(model_path, map_location=self.device, weights_only=True)
            self.vit_model.load_state_dict(state_dict)
            self.vit_model.to(self.device)
            self.vit_model.eval()
            logger.info("ViT classifier loaded successfully")
        else:
            logger.warning(
                f"ViT model not found at {model_path}. "
                "Using pretrained ImageNet ViT as fallback."
            )
            self.vit_model = models.vit_b_16(weights=models.ViT_B_16_Weights.DEFAULT)
            self.vit_model.heads = nn.Sequential(
                nn.Linear(self.vit_model.heads[0].in_features, 256),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(256, len(self.CLASSES)),
            )
            self.vit_model.to(self.device)
            self.vit_model.eval()

    async def load_qwen_model(self):
        """Load Qwen2.5-VL model for visual question answering on histopathology."""
        try:
            from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

            logger.info(f"Loading Qwen model: {settings.QWEN_MODEL_ID}")
            self.qwen_processor = AutoProcessor.from_pretrained(
                settings.QWEN_MODEL_ID,
                trust_remote_code=True,
                token=settings.HF_TOKEN or None,
            )
            self.qwen_model = Qwen2VLForConditionalGeneration.from_pretrained(
                settings.QWEN_MODEL_ID,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None,
                trust_remote_code=True,
                token=settings.HF_TOKEN or None,
            )
            logger.info("Qwen model loaded successfully")
        except Exception as e:
            logger.warning(f"Failed to load Qwen model: {e}. Qwen analysis unavailable.")

    async def classify_image(self, image_path: str) -> dict:
        """Classify a breast cancer histopathology image.

        Returns classification result with confidence scores.
        """
        start_time = time.time()
        image = Image.open(image_path).convert("RGB")

        results = {}

        # ViT classification
        if self.vit_model is not None:
            vit_result = await self._classify_vit(image)
            results["vit"] = vit_result

        # Qwen VL classification
        if self.qwen_model is not None:
            qwen_result = await self._classify_qwen(image_path)
            results["qwen"] = qwen_result

        # Ensemble if both available
        if "vit" in results and "qwen" in results:
            ensemble = self._ensemble_predictions(results["vit"], results["qwen"])
        elif "vit" in results:
            ensemble = results["vit"]
        elif "qwen" in results:
            ensemble = results["qwen"]
        else:
            raise RuntimeError("No classification models available")

        processing_time = (time.time() - start_time) * 1000

        return {
            "prediction": ensemble["prediction"],
            "confidence": ensemble["confidence"],
            "class_probabilities": ensemble["class_probabilities"],
            "model_used": ensemble.get("model_used", "ensemble"),
            "processing_time_ms": processing_time,
            "individual_results": results,
        }

    async def _classify_vit(self, image: Image.Image) -> dict:
        """Run ViT-based classification."""
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.vit_model(input_tensor)
            probabilities = torch.softmax(logits, dim=1).cpu().numpy()[0]

        pred_idx = int(np.argmax(probabilities))
        return {
            "prediction": self.CLASSES[pred_idx],
            "confidence": float(probabilities[pred_idx]),
            "class_probabilities": {
                cls: float(prob) for cls, prob in zip(self.CLASSES, probabilities)
            },
            "model_used": "vit_b_16",
        }

    async def _classify_qwen(self, image_path: str) -> dict:
        """Use Qwen2.5-VL for visual classification of histopathology images."""
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": f"file://{image_path}"},
                    {
                        "type": "text",
                        "text": (
                            "You are an expert pathologist analyzing a breast tissue "
                            "histopathology image. Classify this image as either 'benign' "
                            "or 'malignant'. Respond with ONLY a JSON object: "
                            '{"prediction": "benign" or "malignant", '
                            '"confidence": 0.0-1.0, '
                            '"reasoning": "brief explanation"}'
                        ),
                    },
                ],
            }
        ]

        text = self.qwen_processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.qwen_processor(
            text=[text], images=[Image.open(image_path)], return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            generated_ids = self.qwen_model.generate(**inputs, max_new_tokens=200)
            output = self.qwen_processor.batch_decode(
                generated_ids[:, inputs.input_ids.shape[1]:],
                skip_special_tokens=True,
            )[0]

        import json
        try:
            result = json.loads(output.strip())
            prediction = result.get("prediction", "benign").lower()
            confidence = float(result.get("confidence", 0.5))
        except (json.JSONDecodeError, ValueError):
            prediction = "malignant" if "malignant" in output.lower() else "benign"
            confidence = 0.7

        return {
            "prediction": prediction,
            "confidence": confidence,
            "class_probabilities": {
                prediction: confidence,
                "benign" if prediction == "malignant" else "malignant": 1 - confidence,
            },
            "model_used": "qwen2.5-vl",
            "raw_output": output,
        }

    def _ensemble_predictions(self, vit_result: dict, qwen_result: dict) -> dict:
        """Combine predictions from multiple models using weighted averaging."""
        vit_weight = 0.6
        qwen_weight = 0.4

        ensemble_probs = {}
        for cls in self.CLASSES:
            vit_prob = vit_result["class_probabilities"].get(cls, 0)
            qwen_prob = qwen_result["class_probabilities"].get(cls, 0)
            ensemble_probs[cls] = vit_weight * vit_prob + qwen_weight * qwen_prob

        pred_class = max(ensemble_probs, key=ensemble_probs.get)
        return {
            "prediction": pred_class,
            "confidence": ensemble_probs[pred_class],
            "class_probabilities": ensemble_probs,
            "model_used": "ensemble(vit+qwen)",
        }


# Singleton instance
classifier = BreastCancerClassifier()
