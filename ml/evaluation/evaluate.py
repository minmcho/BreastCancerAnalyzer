"""Model evaluation script with comprehensive metrics and reporting.

Evaluates trained classification models on held-out test data and
generates a detailed performance report.

Usage:
    python -m ml.evaluation.evaluate --model models/weights/breast_cancer_classifier.pt
"""

import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torchvision import transforms, datasets, models
from torch.utils.data import DataLoader
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
)
from loguru import logger


def load_model(model_path: str, device: torch.device) -> nn.Module:
    """Load a trained ViT classifier."""
    model = models.vit_b_16(weights=None)
    model.heads = nn.Sequential(
        nn.Linear(model.heads[0].in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(256, 2),
    )

    if Path(model_path).exists():
        state_dict = torch.load(model_path, map_location=device, weights_only=True)
        model.load_state_dict(state_dict)
        logger.info(f"Model loaded from {model_path}")
    else:
        logger.warning(f"Model file not found at {model_path}, using random weights")

    model.to(device)
    model.eval()
    return model


@torch.no_grad()
def run_evaluation(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
) -> dict:
    """Run inference and collect predictions."""
    all_preds = []
    all_labels = []
    all_probs = []

    for images, labels in loader:
        images = images.to(device)
        outputs = model(images)
        probs = torch.softmax(outputs, dim=1).cpu().numpy()
        preds = outputs.argmax(dim=1).cpu().numpy()

        all_preds.extend(preds)
        all_labels.extend(labels.numpy())
        all_probs.extend(probs)

    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    all_probs = np.array(all_probs)

    # Metrics
    metrics = {
        "accuracy": accuracy_score(all_labels, all_preds),
        "precision": precision_score(all_labels, all_preds, average="binary"),
        "recall": recall_score(all_labels, all_preds, average="binary"),
        "f1": f1_score(all_labels, all_preds, average="binary"),
        "auc_roc": roc_auc_score(all_labels, all_probs[:, 1]),
    }

    cm = confusion_matrix(all_labels, all_preds)
    report = classification_report(
        all_labels, all_preds, target_names=["benign", "malignant"]
    )

    return {
        "metrics": metrics,
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
        "num_samples": len(all_labels),
    }


def main():
    parser = argparse.ArgumentParser(description="Evaluate breast cancer classifier")
    parser.add_argument("--model", type=str, default="models/weights/breast_cancer_classifier.pt")
    parser.add_argument("--data-dir", type=str, default="data/datasets/histopathology/test")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    data_path = Path(args.data_dir)
    if data_path.exists():
        test_dataset = datasets.ImageFolder(str(data_path), transform=transform)
    else:
        logger.warning(f"Test data not found at {data_path}. Using synthetic data.")
        from torch.utils.data import TensorDataset
        x = torch.randn(100, 3, 224, 224)
        y = torch.randint(0, 2, (100,))
        test_dataset = TensorDataset(x, y)

    test_loader = DataLoader(
        test_dataset, batch_size=args.batch_size, shuffle=False, num_workers=4
    )

    model = load_model(args.model, device)
    results = run_evaluation(model, test_loader, device)

    logger.info("\n=== Evaluation Results ===")
    for metric, value in results["metrics"].items():
        logger.info(f"{metric}: {value:.4f}")

    logger.info(f"\nConfusion Matrix:\n{np.array(results['confusion_matrix'])}")
    logger.info(f"\n{results['classification_report']}")

    # Log to MLflow if available
    try:
        import mlflow
        mlflow.set_experiment("breast_cancer_classifier")
        with mlflow.start_run(run_name="evaluation"):
            mlflow.log_metrics(results["metrics"])
            logger.info("Results logged to MLflow")
    except Exception:
        pass


if __name__ == "__main__":
    main()
