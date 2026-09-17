import sys
import torch
from torchvision import transforms, models
from PIL import Image
from torch import nn
from pathlib import Path

MODEL_PATH = Path("ai/models/e_waste_classifier.pth")
IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# Check image path
if len(sys.argv) < 2:
    print("Usage:")
    print('python ai\\predict_one.py "path_to_image"')
    sys.exit()

image_path = Path(sys.argv[1])

if not image_path.exists():
    print("Image not found:", image_path)
    sys.exit()

# Load trained model
checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE
)

classes = checkpoint["classes"]

model = models.mobilenet_v3_small(
    weights=None
)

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

# Load image
image = Image.open(image_path).convert("RGB")

image_tensor = transform(
    image
).unsqueeze(0).to(DEVICE)

# Prediction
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

predicted_class = classes[
    prediction.item()
]

confidence_percent = (
    confidence.item() * 100
)

print("\n" + "=" * 45)
print("ECO-LINK AI WASTE CLASSIFIER")
print("=" * 45)

print("Image:", image_path.name)
print("Prediction:", predicted_class)
print(
    "Confidence:",
    f"{confidence_percent:.2f}%"
)

print("=" * 45)
image.show()