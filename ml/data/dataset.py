"""Dataset classes for breast cancer histopathology images.

Supports BreakHis and custom datasets with configurable augmentation.
"""

import os
from pathlib import Path
from typing import Optional

import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image


class BreastHistopathologyDataset(Dataset):
    """Dataset for breast cancer histopathology classification.

    Expects directory structure:
        root/
            benign/
                image1.png
                ...
            malignant/
                image1.png
                ...
    """

    CLASSES = ["benign", "malignant"]

    def __init__(
        self,
        root_dir: str,
        transform: Optional[transforms.Compose] = None,
        split: str = "train",
    ):
        self.root_dir = Path(root_dir)
        self.transform = transform or self._default_transform(split)
        self.samples: list[tuple[str, int]] = []

        for label_idx, class_name in enumerate(self.CLASSES):
            class_dir = self.root_dir / class_name
            if not class_dir.exists():
                continue
            for img_path in class_dir.iterdir():
                if img_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".tiff", ".tif"):
                    self.samples.append((str(img_path), label_idx))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, int]:
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, label

    @staticmethod
    def _default_transform(split: str) -> transforms.Compose:
        if split == "train":
            return transforms.Compose([
                transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
                transforms.RandomHorizontalFlip(),
                transforms.RandomVerticalFlip(),
                transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
                transforms.RandomRotation(15),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225],
                ),
            ])
        return transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])


def create_dataloaders(
    data_dir: str,
    batch_size: int = 32,
    num_workers: int = 4,
    val_split: float = 0.2,
) -> tuple[DataLoader, DataLoader]:
    """Create train and validation data loaders.

    Args:
        data_dir: Root directory containing benign/ and malignant/ folders.
        batch_size: Batch size for training.
        num_workers: Number of data loading workers.
        val_split: Fraction of data to use for validation.

    Returns:
        Tuple of (train_loader, val_loader).
    """
    full_dataset = BreastHistopathologyDataset(data_dir, split="train")

    val_size = int(len(full_dataset) * val_split)
    train_size = len(full_dataset) - val_size

    train_dataset, val_dataset = torch.utils.data.random_split(
        full_dataset, [train_size, val_size]
    )

    # Override transform for validation split
    val_transform = BreastHistopathologyDataset._default_transform("val")

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True,
        drop_last=True,
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True,
    )

    return train_loader, val_loader


class SurvivalDataset:
    """Tabular dataset for survival analysis.

    Loads CSV files with clinical features and survival outcomes.
    """

    FEATURE_COLUMNS = [
        "age",
        "tumor_size_cm",
        "tumor_grade",
        "lymph_nodes_positive",
        "er_status",
        "pr_status",
        "her2_status",
        "stage_numeric",
    ]

    def __init__(self, csv_path: str):
        import pandas as pd

        self.df = pd.read_csv(csv_path)
        self._preprocess()

    def _preprocess(self) -> None:
        """Encode stage and boolean columns."""
        stage_map = {"I": 1, "II": 2, "III": 3, "IV": 4}
        if "stage" in self.df.columns:
            self.df["stage_numeric"] = self.df["stage"].map(stage_map).fillna(2)

        for col in ["er_status", "pr_status", "her2_status"]:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype(int)

    @property
    def features(self):
        """Return feature matrix as numpy array."""
        available = [c for c in self.FEATURE_COLUMNS if c in self.df.columns]
        return self.df[available].values

    @property
    def durations(self):
        """Return survival durations."""
        return self.df["survival_months"].values

    @property
    def events(self):
        """Return event indicators (1 = event occurred)."""
        return self.df["event"].values
