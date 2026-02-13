"""Tumor segmentation using SAM 2 (Segment Anything Model 2/3).

Segments tumor regions in breast histopathology images and calculates
morphological features used downstream for classification and survival analysis.
"""

import time
import uuid
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from loguru import logger

from backend.app.core.config import settings


class TumorSegmenter:
    """SAM2-based tumor segmentation for breast histopathology images."""

    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.predictor = None

    async def load_model(self):
        """Load SAM2 model for automatic and prompted segmentation."""
        model_path = Path(settings.SAM_MODEL_PATH)

        try:
            from sam2.build_sam import build_sam2
            from sam2.sam2_image_predictor import SAM2ImagePredictor

            if model_path.exists():
                logger.info(f"Loading SAM2 model from {model_path}")
                self.model = build_sam2(
                    config_file="sam2_hiera_l.yaml",
                    ckpt_path=str(model_path),
                    device=str(self.device),
                )
            else:
                logger.info("Loading SAM2 model from HuggingFace")
                self.model = build_sam2(
                    config_file="sam2_hiera_l.yaml",
                    ckpt_path=None,
                    device=str(self.device),
                )

            self.predictor = SAM2ImagePredictor(self.model)
            logger.info("SAM2 model loaded successfully")

        except ImportError:
            logger.warning(
                "SAM2 not installed. Install with: pip install segment-anything-2. "
                "Falling back to contour-based segmentation."
            )
        except Exception as e:
            logger.warning(f"Failed to load SAM2: {e}. Using fallback segmentation.")

    async def segment_image(
        self,
        image_path: str,
        point_coords: list[list[int]] | None = None,
        point_labels: list[int] | None = None,
        auto_detect: bool = True,
    ) -> dict:
        """Segment tumor regions in the given image.

        Args:
            image_path: Path to the histopathology image.
            point_coords: Optional prompt points [[x, y], ...] for guided segmentation.
            point_labels: Labels for prompt points (1=foreground, 0=background).
            auto_detect: If True, automatically detect tumor center for prompting.
        """
        start_time = time.time()
        image = cv2.imread(image_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        if self.predictor is not None:
            masks, scores = await self._segment_sam(
                image_rgb, point_coords, point_labels, auto_detect
            )
        else:
            masks, scores = self._segment_fallback(image_rgb)

        # Select best mask
        best_idx = int(np.argmax(scores))
        best_mask = masks[best_idx]

        # Compute morphological features
        features = self._compute_features(best_mask, image_rgb)

        # Save outputs
        output_dir = Path(settings.UPLOAD_DIR) / "segmentation"
        output_dir.mkdir(parents=True, exist_ok=True)
        run_id = uuid.uuid4().hex[:8]

        mask_path = output_dir / f"mask_{run_id}.png"
        overlay_path = output_dir / f"overlay_{run_id}.png"

        cv2.imwrite(str(mask_path), (best_mask * 255).astype(np.uint8))

        overlay = self._create_overlay(image_rgb, best_mask)
        cv2.imwrite(str(overlay_path), cv2.cvtColor(overlay, cv2.COLOR_RGB2BGR))

        processing_time = (time.time() - start_time) * 1000

        return {
            "mask_path": str(mask_path),
            "overlay_path": str(overlay_path),
            "tumor_area_px": features["area_px"],
            "tumor_perimeter_px": features["perimeter_px"],
            "circularity": features["circularity"],
            "solidity": features["solidity"],
            "aspect_ratio": features["aspect_ratio"],
            "mean_intensity": features["mean_intensity"],
            "score": float(scores[best_idx]),
            "num_regions": features["num_regions"],
            "processing_time_ms": processing_time,
            "model_used": "sam2" if self.predictor else "contour_fallback",
        }

    async def _segment_sam(
        self,
        image_rgb: np.ndarray,
        point_coords: list | None,
        point_labels: list | None,
        auto_detect: bool,
    ) -> tuple[np.ndarray, np.ndarray]:
        """Segment using SAM2 with optional point prompts."""
        self.predictor.set_image(image_rgb)

        if point_coords is not None:
            coords = np.array(point_coords)
            labels = np.array(point_labels or [1] * len(point_coords))
        elif auto_detect:
            coords, labels = self._auto_detect_tumor_center(image_rgb)
        else:
            coords, labels = None, None

        masks, scores, _ = self.predictor.predict(
            point_coords=coords,
            point_labels=labels,
            multimask_output=True,
        )
        return masks, scores

    def _segment_fallback(self, image_rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Fallback contour-based segmentation when SAM is not available."""
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        blurred = cv2.GaussianBlur(gray, (11, 11), 0)

        # Adaptive thresholding for histopathology
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 10
        )

        # Morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=3)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=2)

        mask = (cleaned > 0).astype(np.float32)
        return np.array([mask]), np.array([0.5])

    def _auto_detect_tumor_center(
        self, image_rgb: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """Automatically detect likely tumor center using color analysis."""
        # Convert to HSV to detect dense staining (hematoxylin)
        hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
        # Purple/blue staining regions typical in malignant tissue
        lower = np.array([100, 50, 50])
        upper = np.array([170, 255, 200])
        mask = cv2.inRange(hsv, lower, upper)

        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        moments = cv2.moments(mask)
        if moments["m00"] > 0:
            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])
        else:
            h, w = image_rgb.shape[:2]
            cx, cy = w // 2, h // 2

        coords = np.array([[cx, cy]])
        labels = np.array([1])
        return coords, labels

    def _compute_features(self, mask: np.ndarray, image_rgb: np.ndarray) -> dict:
        """Compute morphological features from the segmentation mask."""
        binary = (mask > 0.5).astype(np.uint8)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        total_area = 0.0
        total_perimeter = 0.0
        max_contour = None
        max_area = 0

        for contour in contours:
            area = cv2.contourArea(contour)
            total_area += area
            total_perimeter += cv2.arcLength(contour, True)
            if area > max_area:
                max_area = area
                max_contour = contour

        if max_contour is not None and len(max_contour) >= 5:
            hull = cv2.convexHull(max_contour)
            hull_area = cv2.contourArea(hull)
            solidity = max_area / hull_area if hull_area > 0 else 0

            _, (w, h), _ = cv2.minAreaRect(max_contour)
            aspect_ratio = max(w, h) / min(w, h) if min(w, h) > 0 else 1
        else:
            solidity = 0
            aspect_ratio = 1

        circularity = (
            (4 * np.pi * total_area) / (total_perimeter ** 2)
            if total_perimeter > 0
            else 0
        )

        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        mean_intensity = float(np.mean(gray[binary > 0])) if np.any(binary > 0) else 0

        return {
            "area_px": total_area,
            "perimeter_px": total_perimeter,
            "circularity": circularity,
            "solidity": solidity,
            "aspect_ratio": aspect_ratio,
            "mean_intensity": mean_intensity,
            "num_regions": len(contours),
        }

    def _create_overlay(self, image_rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Create a colored overlay of the segmentation on the original image."""
        overlay = image_rgb.copy()
        binary = (mask > 0.5).astype(bool)

        # Red overlay for tumor region
        color_mask = np.zeros_like(overlay)
        color_mask[binary] = [255, 0, 0]

        overlay = cv2.addWeighted(overlay, 0.7, color_mask, 0.3, 0)

        # Draw contour outlines
        contour_mask = (mask > 0.5).astype(np.uint8)
        contours, _ = cv2.findContours(contour_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(overlay, contours, -1, (0, 255, 0), 2)

        return overlay


# Singleton instance
segmenter = TumorSegmenter()
