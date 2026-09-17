import torch
from torchvision import transforms, models
from PIL import Image
from pathlib import Path
from torch import nn

# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

MODEL_PATH = Path("ai/models/waste_classifier.pth")
IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)

classes = checkpoint["classes"]

print("Classes:")
for i, name in enumerate(classes):
    print(f"{i}: {name}")

# --------------------------------------------------
# CREATE MODEL ARCHITECTURE
# --------------------------------------------------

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

# --------------------------------------------------
# IMAGE PREPROCESSING
# --------------------------------------------------

transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# --------------------------------------------------
# TEST OUR PHOTOS
# --------------------------------------------------

test_folders = [
    Path("ai/test_images/e_waste"),
    Path("ai/test_images/non_e_waste")
]

print("\n" + "=" * 60)
print("TESTING ECO-LINK PHOTOS")
print("=" * 60)

for folder in test_folders:

    for image_path in folder.iterdir():

        if image_path.suffix.lower() not in [
            ".jpg", ".jpeg", ".png", ".webp"
        ]:
            continue

        image = Image.open(image_path).convert("RGB")

        image_tensor = transform(image)
        image_tensor = image_tensor.unsqueeze(0)
        image_tensor = image_tensor.to(DEVICE)

        with torch.no_grad():

            output = model(image_tensor)

            probabilities = torch.softmax(
                output,
                dim=1
            )

            confidence, prediction = torch.max(
                probabilities,
                dim=1
            )

        predicted_class = classes[prediction.item()]
        confidence_percent = confidence.item() * 100

        if predicted_class == "Electronic waste":
            e_waste = "YES"
        else:
            e_waste = "NO"

        print(f"\nImage: {image_path.name}")
        print(f"Predicted category: {predicted_class}")
        print(f"Confidence: {confidence_percent:.2f}%")
        print(f"E-WASTE: {e_waste}")