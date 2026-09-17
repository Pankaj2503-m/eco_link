import torch
from torch import nn, optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
from pathlib import Path

# ==================================================
# SETTINGS
# ==================================================

DATA_DIR = Path("ai/waste_data")
MODEL_DIR = Path("ai/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 16
EPOCHS = 12
IMAGE_SIZE = 224
LEARNING_RATE = 0.0001

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("Using device:", DEVICE)


# ==================================================
# IMAGE TRANSFORMS
# ==================================================

train_transform = transforms.Compose([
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

test_transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ==================================================
# CREATE BINARY DATASET
# ==================================================

# We use:
# Electronic waste -> E-WASTE
# All other categories -> NON-E-WASTE

SOURCE_CLASSES = {
    "Electronic waste": "E-WASTE",
    "General waste": "NON-E-WASTE",
    "Glass waste": "NON-E-WASTE",
    "Hazardous waste": "NON-E-WASTE",
    "Medicinal waste": "NON-E-WASTE",
    "Metal waste": "NON-E-WASTE",
    "Organic waste": "NON-E-WASTE",
    "Paper and cardboard waste": "NON-E-WASTE",
    "Plastic waste": "NON-E-WASTE"
}


# ==================================================
# COPY DATA INTO BINARY FOLDERS
# ==================================================

import shutil

BINARY_DIR = Path("ai/e_waste_data")

if not BINARY_DIR.exists():

    print("\nCreating binary dataset...")

    for split in ["train", "val", "test"]:
        for binary_class in ["E-WASTE", "NON-E-WASTE"]:
            (BINARY_DIR / split / binary_class).mkdir(
                parents=True,
                exist_ok=True
            )

    for split in ["train", "val", "test"]:

        source_split = DATA_DIR / split

        for source_class, binary_class in SOURCE_CLASSES.items():

            source_folder = source_split / source_class
            destination_folder = (
                BINARY_DIR / split / binary_class
            )

            if not source_folder.exists():
                continue

            for image in source_folder.iterdir():

                if image.is_file():

                    shutil.copy2(
                        image,
                        destination_folder / image.name
                    )

    print("Binary dataset created!")

else:

    print("\nBinary dataset already exists.")


# ==================================================
# LOAD DATA
# ==================================================

train_dataset = datasets.ImageFolder(
    BINARY_DIR / "train",
    transform=train_transform
)

val_dataset = datasets.ImageFolder(
    BINARY_DIR / "val",
    transform=test_transform
)

test_dataset = datasets.ImageFolder(
    BINARY_DIR / "test",
    transform=test_transform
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


# ==================================================
# LOAD PRETRAINED MOBILENETV3
# ==================================================

print("\nLoading MobileNetV3-Small...")

weights = models.MobileNet_V3_Small_Weights.DEFAULT

model = models.mobilenet_v3_small(
    weights=weights
)


# Freeze pretrained feature layers

for parameter in model.features.parameters():
    parameter.requires_grad = False


# ==================================================
# REPLACE FINAL CLASSIFIER
# ==================================================

model.classifier[3] = nn.Linear(
    model.classifier[3].in_features,
    2
)

model = model.to(DEVICE)


# ==================================================
# HANDLE CLASS IMBALANCE
# ==================================================

# Calculate number of images in each class

class_counts = []

for class_name in train_dataset.classes:

    class_folder = (
        BINARY_DIR /
        "train" /
        class_name
    )

    count = len([
        x for x in class_folder.iterdir()
        if x.is_file()
    ])

    class_counts.append(count)

print("\nClass counts:")
for name, count in zip(
    train_dataset.classes,
    class_counts
):
    print(f"{name}: {count}")


# Give the smaller E-WASTE class more importance

class_weights = torch.tensor(
    [
        1.0 / count
        for count in class_counts
    ],
    dtype=torch.float32
)

class_weights = (
    class_weights /
    class_weights.sum()
    * len(class_weights)
)

class_weights = class_weights.to(DEVICE)

criterion = nn.CrossEntropyLoss(
    weight=class_weights
)


# ==================================================
# OPTIMIZER
# ==================================================

optimizer = optim.Adam(
    model.classifier[3].parameters(),
    lr=LEARNING_RATE
)


# ==================================================
# TRAIN
# ==================================================

best_val_accuracy = 0.0

print("\nStarting E-WASTE training...\n")

for epoch in range(EPOCHS):

    model.train()

    running_loss = 0.0
    correct = 0
    total = 0

    for images, labels in train_loader:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()

        outputs = model(images)

        loss = criterion(
            outputs,
            labels
        )

        loss.backward()

        optimizer.step()

        running_loss += loss.item()

        _, predictions = torch.max(
            outputs,
            1
        )

        total += labels.size(0)

        correct += (
            predictions == labels
        ).sum().item()

    train_accuracy = (
        100 * correct / total
    )


    # ==================================================
    # VALIDATION
    # ==================================================

    model.eval()

    val_correct = 0
    val_total = 0

    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(DEVICE)
            labels = labels.to(DEVICE)

            outputs = model(images)

            _, predictions = torch.max(
                outputs,
                1
            )

            val_total += labels.size(0)

            val_correct += (
                predictions == labels
            ).sum().item()

    val_accuracy = (
        100 * val_correct / val_total
    )

    print(
        f"Epoch [{epoch + 1}/{EPOCHS}] "
        f"Train Acc: {train_accuracy:.2f}% "
        f"Val Acc: {val_accuracy:.2f}%"
    )


    # ==================================================
    # SAVE BEST MODEL
    # ==================================================

    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy

        torch.save(
            {
                "model_state_dict":
                    model.state_dict(),

                "classes":
                    train_dataset.classes
            },
            MODEL_DIR /
            "e_waste_classifier.pth"
        )

        print(
            "  ✓ Best e-waste model saved!"
        )


# ==================================================
# FINAL TEST
# ==================================================

print("\nLoading best model...")

checkpoint = torch.load(
    MODEL_DIR /
    "e_waste_classifier.pth",
    map_location=DEVICE
)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model.eval()

correct = 0
total = 0

with torch.no_grad():

    for images, labels in test_loader:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        outputs = model(images)

        _, predictions = torch.max(
            outputs,
            1
        )

        total += labels.size(0)

        correct += (
            predictions == labels
        ).sum().item()


test_accuracy = (
    100 * correct / total
)


# ==================================================
# RESULT
# ==================================================

print("\n" + "=" * 55)
print("E-WASTE MODEL TRAINING COMPLETE")
print("=" * 55)

print(
    f"Best validation accuracy: "
    f"{best_val_accuracy:.2f}%"
)

print(
    f"Test accuracy: "
    f"{test_accuracy:.2f}%"
)

print("\nModel saved to:")

print(
    MODEL_DIR /
    "e_waste_classifier.pth"
)