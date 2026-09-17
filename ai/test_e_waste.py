import torch
from torchvision import transforms, models
from PIL import Image
from pathlib import Path
from torch import nn

MODEL_PATH = Path("ai/models/e_waste_classifier.pth")
IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# Load model
checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)

classes = checkpoint["classes"]

print("Classes:")
for i, name in enumerate(classes):
    print(f"{i}: {name}")

# Create model
model = models.mobilenet_v3_small(weights=None)

model.classifier[3] = nn.Linear(
    model.classifier[3].in_features,
    len(classes)
)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model = model.to(DEVICE)
model.eval()

# Image preprocessing
transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

folders = [
    Path("ai/test_images/e_waste"),
    Path("ai/test_images/non_e_waste")
]

print("\n" + "=" * 60)
print("TESTING E-WASTE CLASSIFIER")
print("=" * 60)

for folder in folders:

    print("\nFolder:", folder.name)

    for image_path in sorted(folder.iterdir()):

        if image_path.suffix.lower() not in [
            ".jpg",
            ".jpeg",
            ".png",
            ".webp"
        ]:
            continue

        image = Image.open(
            image_path
        ).convert("RGB")

        image_tensor = transform(
            image
        ).unsqueeze(0).to(DEVICE)

        with torch.no_grad():

            output = model(
                image_tensor
            )

            probabilities = torch.softmax(
                output,
                dim=1
            )

            confidence, prediction = torch.max(
                probabilities,
                dim=1
            )

        predicted_class = classes[
            prediction.item()
        ]

        confidence_percent = (
            confidence.item() * 100
        )

        print("\nImage:", image_path.name)
        print(
            "Prediction:",
            predicted_class
        )
        print(
            "Confidence:",
            f"{confidence_percent:.2f}%"
        )

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)