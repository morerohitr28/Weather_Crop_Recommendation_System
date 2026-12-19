
import pickle
import numpy as np

from pathlib import Path
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from utils.soil_features import extract_from_path


ROOT = Path(__file__).resolve().parent

DATA_DIR = ROOT / "data" / "soil_image"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

CLASSES = {
    "non_soil": 0,
    "soil": 1
}

X = []
y = []

print("Loading binary soil dataset...")

for folder_name, label in CLASSES.items():

    folder = DATA_DIR / folder_name

    if not folder.exists():
        print(f"Missing folder: {folder}")
        continue

    count = 0

    for image_path in folder.rglob("*"):

        if image_path.suffix.lower() not in EXTENSIONS:
            continue

        try:

            features = extract_from_path(image_path)

            X.append(features)
            y.append(label)

            count += 1

        except Exception as e:

            print(f"Skipped {image_path.name}: {e}")

    print(f"{folder_name}: {count} images")


if len(set(y)) != 2:
    raise ValueError(
        "Both soil and non-soil images are required."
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
        class_weight="balanced",
        probability=True,
        random_state=42
    )
)

print("Training HOG + HSV + SVM model...")

model.fit(X, y)

model_path = MODEL_DIR / "soil_binary_model.pkl"

with open(model_path, "wb") as file:

    pickle.dump(model, file)

print("Binary model trained successfully!")
print("Model saved:", model_path)
