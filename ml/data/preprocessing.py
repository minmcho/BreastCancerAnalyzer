"""Image preprocessing utilities for histopathology analysis.

Includes stain normalization, tile extraction, and quality filtering.
"""

from typing import Optional

import numpy as np
from PIL import Image


def normalize_stain(
    image: np.ndarray,
    target_means: Optional[np.ndarray] = None,
    target_stds: Optional[np.ndarray] = None,
) -> np.ndarray:
    """Apply simple stain normalization to H&E histopathology images.

    Uses channel-wise mean/std normalization to match a reference distribution.

    Args:
        image: RGB image as numpy array (H, W, 3), uint8.
        target_means: Target mean per channel. Defaults to typical H&E values.
        target_stds: Target std per channel. Defaults to typical H&E values.

    Returns:
        Normalized image as uint8 numpy array.
    """
    if target_means is None:
        target_means = np.array([180.0, 140.0, 175.0])
    if target_stds is None:
        target_stds = np.array([40.0, 50.0, 35.0])

    img_float = image.astype(np.float64)
    src_means = img_float.mean(axis=(0, 1))
    src_stds = img_float.std(axis=(0, 1)) + 1e-6

    normalized = (img_float - src_means) / src_stds * target_stds + target_means
    return np.clip(normalized, 0, 255).astype(np.uint8)


def extract_tiles(
    image: np.ndarray,
    tile_size: int = 224,
    stride: int = 224,
    tissue_threshold: float = 0.3,
) -> list[np.ndarray]:
    """Extract tiles from a whole-slide image region.

    Filters out tiles that are mostly background (white).

    Args:
        image: Input image as numpy array (H, W, 3).
        tile_size: Size of each tile (square).
        stride: Stride between tiles.
        tissue_threshold: Minimum fraction of tissue pixels to keep a tile.

    Returns:
        List of tile images.
    """
    h, w = image.shape[:2]
    tiles = []

    for y in range(0, h - tile_size + 1, stride):
        for x in range(0, w - tile_size + 1, stride):
            tile = image[y : y + tile_size, x : x + tile_size]
            if _tissue_ratio(tile) >= tissue_threshold:
                tiles.append(tile)

    return tiles


def _tissue_ratio(tile: np.ndarray) -> float:
    """Compute fraction of tissue pixels (non-white) in a tile."""
    gray = np.mean(tile, axis=2)
    tissue_pixels = np.sum(gray < 220)
    return tissue_pixels / gray.size


def filter_quality(
    image: np.ndarray,
    min_std: float = 10.0,
    max_white_ratio: float = 0.8,
) -> bool:
    """Check if an image meets quality criteria.

    Args:
        image: RGB image as numpy array.
        min_std: Minimum standard deviation (filters blank images).
        max_white_ratio: Maximum ratio of near-white pixels.

    Returns:
        True if image passes quality checks.
    """
    if image.std() < min_std:
        return False

    gray = np.mean(image, axis=2)
    white_ratio = np.sum(gray > 230) / gray.size
    if white_ratio > max_white_ratio:
        return False

    return True
