from transformers import pipeline
from pathlib import Path

# Load the pretrained CLIP vision model
classifier = pipeline(
    "zero-shot-image-classification",
    model="openai/clip-vit-base-patch32"
)

# Folders containing our test images
folders = {
    "E-WASTE": Path("ai/test_images/e_waste"),
    "NON-E-WASTE": Path("ai/test_images/non_e_waste")
}

# Categories given to the AI
labels = [
    "electronic waste",
    "non-electronic waste"
]

# Test every image
for expected_class, folder in folders.items():

    print("\n" + "=" * 50)
    print(f"Testing {expected_class}")
    print("=" * 50)

    for image_path in folder.iterdir():

        if image_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue

        results = classifier(
            str(image_path),
            candidate_labels=labels
        )

        best = results[0]

        print(f"\nImage: {image_path.name}")
        print(f"Prediction: {best['label']}")
        print(f"Confidence: {best['score'] * 100:.2f}%")