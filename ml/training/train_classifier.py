"""Training script for the breast cancer image classifier.

Trains a Vision Transformer (ViT-B/16) on breast histopathology images
with transfer learning, data augmentation, and MLflow tracking.

Usage:
    python -m ml.training.train_classifier --config ml/configs/classifier_train.yaml
"""

import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms, models
from loguru import logger


def build_model(num_classes: int = 2, dropout: float = 0.3) -> nn.Module:
    """Build a ViT-B/16 model with a custom classification head."""
    model = models.vit_b_16(weights=models.ViT_B_16_Weights.DEFAULT)

    # Replace classification head
    model.heads = nn.Sequential(
        nn.Linear(model.heads[0].in_features, 256),
        nn.ReLU(),
        nn.Dropout(dropout),
        nn.Linear(256, num_classes),
    )
    return model


def get_transforms(image_size: int = 224):
    """Get training and validation transforms."""
    train_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    return train_transform, val_transform


def train_one_epoch(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    device: torch.device,
    epoch: int,
) -> float:
    """Train for one epoch and return average loss."""
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0

    for batch_idx, (images, labels) in enumerate(loader):
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        total_loss += loss.item()
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()

        if (batch_idx + 1) % 50 == 0:
            logger.info(
                f"Epoch {epoch} [{batch_idx + 1}/{len(loader)}] "
                f"Loss: {loss.item():.4f} Acc: {100. * correct / total:.1f}%"
            )

    return total_loss / len(loader)


@torch.no_grad()
def evaluate(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
) -> dict:
    """Evaluate model and return metrics."""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    all_preds = []
    all_labels = []

    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        loss = criterion(outputs, labels)

        total_loss += loss.item()
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
        all_preds.extend(predicted.cpu().tolist())
        all_labels.extend(labels.cpu().tolist())

    accuracy = correct / total if total > 0 else 0

    return {
        "val_loss": total_loss / len(loader),
        "val_accuracy": accuracy,
        "predictions": all_preds,
        "labels": all_labels,
    }


def main():
    parser = argparse.ArgumentParser(description="Train breast cancer classifier")
    parser.add_argument("--data-dir", type=str, default="data/datasets/histopathology")
    parser.add_argument("--output", type=str, default="models/weights/breast_cancer_classifier.pt")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--image-size", type=int, default=224)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")

    # Data
    train_transform, val_transform = get_transforms(args.image_size)

    # Try loading from directory structure (class-per-folder)
    data_path = Path(args.data_dir)
    if data_path.exists():
        full_dataset = datasets.ImageFolder(str(data_path), transform=train_transform)
    else:
        logger.warning(f"Data directory {data_path} not found. Using synthetic data for demo.")
        # Create minimal synthetic dataset for demonstration
        from torch.utils.data import TensorDataset
        x = torch.randn(200, 3, args.image_size, args.image_size)
        y = torch.randint(0, 2, (200,))
        full_dataset = TensorDataset(x, y)

    # Split
    n = len(full_dataset)
    n_train = int(0.8 * n)
    n_val = n - n_train
    train_set, val_set = random_split(full_dataset, [n_train, n_val])

    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True, num_workers=4)
    val_loader = DataLoader(val_set, batch_size=args.batch_size, shuffle=False, num_workers=4)

    logger.info(f"Training samples: {n_train}, Validation samples: {n_val}")

    # Model
    model = build_model(num_classes=2).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)

    # MLflow tracking
    try:
        import mlflow
        mlflow.set_experiment("breast_cancer_classifier")
        mlflow.start_run()
        mlflow.log_params({
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "learning_rate": args.lr,
            "model": "vit_b_16",
        })
        tracking = True
    except Exception:
        tracking = False

    # Training loop
    best_val_acc = 0.0
    patience_counter = 0

    for epoch in range(1, args.epochs + 1):
        train_loss = train_one_epoch(model, train_loader, criterion, optimizer, device, epoch)
        metrics = evaluate(model, val_loader, criterion, device)
        scheduler.step()

        logger.info(
            f"Epoch {epoch}/{args.epochs} - "
            f"Train Loss: {train_loss:.4f} - "
            f"Val Loss: {metrics['val_loss']:.4f} - "
            f"Val Acc: {metrics['val_accuracy']:.4f}"
        )

        if tracking:
            mlflow.log_metrics({
                "train_loss": train_loss,
                "val_loss": metrics["val_loss"],
                "val_accuracy": metrics["val_accuracy"],
            }, step=epoch)

        # Save best model
        if metrics["val_accuracy"] > best_val_acc:
            best_val_acc = metrics["val_accuracy"]
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            torch.save(model.state_dict(), str(output_path))
            logger.info(f"New best model saved: {best_val_acc:.4f}")
            patience_counter = 0
        else:
            patience_counter += 1
            if patience_counter >= 5:
                logger.info(f"Early stopping at epoch {epoch}")
                break

    if tracking:
        mlflow.log_metric("best_val_accuracy", best_val_acc)
        mlflow.end_run()

    logger.info(f"Training complete. Best validation accuracy: {best_val_acc:.4f}")


if __name__ == "__main__":
    main()
