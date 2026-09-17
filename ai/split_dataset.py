from pathlib import Path
import random
import shutil

# Original dataset
SOURCE = Path("ai/dataset/WasteSnap_Dataset")

# New dataset
DESTINATION = Path("ai/waste_data")

# Reproducible random split
random.seed(42)

# Split ratios
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# Image formats
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# Create destination folders
for split in ["train", "val", "test"]:
    (DESTINATION / split).mkdir(parents=True, exist_ok=True)

# Process every waste category
for category in SOURCE.iterdir():

    if not category.is_dir():
        continue

    images = [
        image for image in category.iterdir()
        if image.is_file() and image.suffix.lower() in IMAGE_EXTENSIONS
    ]

    random.shuffle(images)

    total = len(images)

    train_end = int(total * TRAIN_RATIO)
    val_end = train_end + int(total * VAL_RATIO)

    train_images = images[:train_end]
    val_images = images[train_end:val_end]
    test_images = images[val_end:]

    print(f"\n{category.name}")
    print(f"Total: {total}")
    print(f"Train: {len(train_images)}")
    print(f"Validation: {len(val_images)}")
    print(f"Test: {len(test_images)}")

    # Create class folders
    for split in ["train", "val", "test"]:
        (DESTINATION / split / category.name).mkdir(
            parents=True,
            exist_ok=True
        )

    # Copy images
    for image in train_images:
        shutil.copy2(
            image,
            DESTINATION / "train" / category.name / image.name
        )

    for image in val_images:
        shutil.copy2(
            image,
            DESTINATION / "val" / category.name / image.name
        )

    for image in test_images:
        shutil.copy2(
            image,
            DESTINATION / "test" / category.name / image.name
        )

print("\nDataset split completed successfully!")