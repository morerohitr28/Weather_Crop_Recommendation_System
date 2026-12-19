
import pickle
import pandas as pd

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "crop_data.csv"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
print("Loading crop dataset...")

df = pd.read_csv(DATA_PATH)

df.columns = df.columns.str.strip()

# Required features
FEATURES = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]

TARGET = "label"

# Validate dataset columns
required_columns = FEATURES + [TARGET]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing dataset columns: {missing_columns}"
    )

# Clean dataset
df = df.dropna(subset=required_columns)

X = df[FEATURES].apply(pd.to_numeric, errors="raise")

# Encode crop names
label_encoder = LabelEncoder()

y = label_encoder.fit_transform(df[TARGET])

print("Total records:", len(df))
print("Total crop categories:", len(label_encoder.classes_))

# Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

# Train model
print("\nTraining crop recommendation model...")

model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print(f"\nTest Accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    zero_division=0
))

# Save crop model
with open(MODEL_DIR / "crop_model.pkl", "wb") as file:
    pickle.dump(model, file)

# Save label encoder
with open(MODEL_DIR / "label_encoder.pkl", "wb") as file:
    pickle.dump(label_encoder, file)

print("\nMODEL TRAINING COMPLETED")

print("crop_model.pkl saved successfully!")
print("label_encoder.pkl saved successfully!")

print("\nAvailable crop categories:")

for crop in label_encoder.classes_:
    print("-", crop)

print("\nCrop recommendation model is ready!")
