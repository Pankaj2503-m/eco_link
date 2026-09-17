import torch
from torch import nn, optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
from pathlib import Path

# --------------------------------------------------
# 1. SETTINGS
# --------------------------------------------------

DATA_DIR = Path("ai/waste_data")
MODEL_DIR = Path("ai/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 16
EPOCHS = 10
IMAGE_SIZE = 224
LEARNING_RATE = 0.0001

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

print("Using device:", DEVICE)


# --------------------------------------------------
# 2. IMAGE TRANSFORMS
# --------------------------------------------------

train_transforms = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(
        brightness=0.2,
        contrast=0.2,
        saturation=0.2
    ),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

test_transforms = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

train_dataset = datasets.ImageFolder(
    DATA_DIR / "train",
    transform=train_transforms
)

val_dataset = datasets.ImageFolder(
    DATA_DIR / "val",
    transform=test_transforms
)

test_dataset = datasets.ImageFolder(
    DATA_DIR / "test",
    transform=test_transforms
)

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

print("\nClasses:")
for i, class_name in enumerate(train_dataset.classes):
    print(i, "->", class_name)

print("\nTraining images:", len(train_dataset))
print("Validation images:", len(val_dataset))
print("Testing images:", len(test_dataset))


# --------------------------------------------------
# 4. LOAD PRETRAINED MOBILENETV3-SMALL
# --------------------------------------------------

print("\nLoading pretrained MobileNetV3-Small...")

weights = models.MobileNet_V3_Small_Weights.DEFAULT

model = models.mobilenet_v3_small(weights=weights)

# Freeze the pretrained layers initially
for parameter in model.features.parameters():
    parameter.requires_grad = False


# --------------------------------------------------
# 5. REPLACE FINAL CLASSIFIER
# --------------------------------------------------

number_of_classes = len(train_dataset.classes)

model.classifier[3] = nn.Linear(
    model.classifier[3].in_features,
    number_of_classes
)

model = model.to(DEVICE)


# --------------------------------------------------
# 6. LOSS AND OPTIMIZER
# --------------------------------------------------

criterion = nn.CrossEntropyLoss()

optimizer = optim.Adam(
    model.classifier[3].parameters(),
    lr=LEARNING_RATE
)


# --------------------------------------------------
# 7. TRAINING
# --------------------------------------------------

best_val_accuracy = 0.0

print("\nStarting training...\n")

for epoch in range(EPOCHS):

    # -----------------------------
    # TRAIN
    # -----------------------------

    model.train()

    running_loss = 0.0
    correct = 0
    total = 0

    for images, labels in train_loader:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()

        outputs = model(images)

        loss = criterion(outputs, labels)

        loss.backward()

        optimizer.step()

        running_loss += loss.item()

        _, predictions = torch.max(outputs, 1)

        total += labels.size(0)
        correct += (predictions == labels).sum().item()

    train_accuracy = 100 * correct / total

    # -----------------------------
    # VALIDATION
    # -----------------------------

    model.eval()

    val_correct = 0
    val_total = 0
    val_loss = 0.0

    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)

            loss = criterion(outputs, labels)

            val_loss += loss.item()

            _, predictions = torch.max(outputs, 1)

            val_total += labels.size(0)
            val_correct += (predictions == labels).sum().item()

    val_accuracy = 100 * val_correct / val_total

    print(
        f"Epoch [{epoch + 1}/{EPOCHS}] "
        f"Train Loss: {running_loss / len(train_loader):.4f} "
        f"Train Acc: {train_accuracy:.2f}% "
        f"Val Loss: {val_loss / len(val_loader):.4f} "
        f"Val Acc: {val_accuracy:.2f}%"
    )

    # Save the best model
    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy

        torch.save(
            {
                "model_state_dict": model.state_dict(),
                "classes": train_dataset.classes
            },
            MODEL_DIR / "waste_classifier.pth"
        )

        print("  ✓ Best model saved!")


# --------------------------------------------------
# 8. FINAL TEST
# --------------------------------------------------

print("\nLoading best model...")

checkpoint = torch.load(
    MODEL_DIR / "waste_classifier.pth",
    map_location=DEVICE
)

model.load_state_dict(checkpoint["model_state_dict"])

model.eval()

correct = 0
total = 0

with torch.no_grad():

    for images, labels in test_loader:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        outputs = model(images)

        _, predictions = torch.max(outputs, 1)

        total += labels.size(0)
        correct += (predictions == labels).sum().item()

test_accuracy = 100 * correct / total

print("\n" + "=" * 50)
print("TRAINING COMPLETE")
print("=" * 50)

print(f"Best validation accuracy: {best_val_accuracy:.2f}%")
print(f"Test accuracy: {test_accuracy:.2f}%")

print("\nModel saved to:")
print(MODEL_DIR / "waste_classifier.pth")