
import pickle
import numpy as np

from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from utils.soil_features import extract_from_path


ROOT = Path(__file__).resolve().parent

DATA_DIR = ROOT / "data" / "soil_image" / "soil"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

SOIL_TYPES = [
    "sandy",
    "clay",
    "loamy",
    "silty",
    "black",
    "red"
]

EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

X = []
y = []

counts = {soil: 0 for soil in SOIL_TYPES}


def get_soil_label(image_path):

    filename = image_path.stem.lower()
    folder = image_path.parent.name.lower()

    for index, soil_type in enumerate(SOIL_TYPES):

        if (
            filename.startswith(soil_type)
            or folder.startswith(soil_type)
        ):
            return index

    return None


print("Loading soil classification dataset...")

for image_path in DATA_DIR.rglob("*"):

    if image_path.suffix.lower() not in EXTENSIONS:
        continue

    label = get_soil_label(image_path)

    if label is None:
        print("Unknown soil type:", image_path.name)
        continue

    try:

        features = extract_from_path(image_path)

        X.append(features)
        y.append(label)

        counts[SOIL_TYPES[label]] += 1

    except Exception as e:

        print(f"Skipped {image_path.name}: {e}")


for soil_type, count in counts.items():

    print(f"{soil_type}: {count} images")


if len(set(y)) != len(SOIL_TYPES):

    raise ValueError(
        "Training images for all six soil types are required."
    )

X = np.asarray(X)
y = np.asarray(y)

print("Total images:", len(X))
print("Total features:", X.shape[1])

model = make_pipeline(

    StandardScaler(),

    SVC(
        kernel="rbf",
        C=10,
        gamma="scale",
        probability=True,
        class_weight="balanced",
        random_state=42
    )
)

print("Training soil type model...")

model.fit(X, y)

model_path = MODEL_DIR / "soil_type_model.pkl"

with open(model_path, "wb") as file:

    pickle.dump(model, file)

print("Soil classification model trained successfully!")
print("Model saved:", model_path)
