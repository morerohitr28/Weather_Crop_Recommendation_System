
import pickle
import pandas as pd
import numpy as np

from pathlib import Path
from functools import lru_cache


ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "crop_model.pkl"

ENCODER_PATH = ROOT / "models" / "label_encoder.pkl"

FEATURES = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall"
]


@lru_cache(maxsize=1)
def load_crop_models():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "crop_model.pkl not found"
        )

    with open(MODEL_PATH, "rb") as file:
        model = pickle.load(file)

    with open(ENCODER_PATH, "rb") as file:
        encoder = pickle.load(file)

    return model, encoder


def predict_crops(soil_data, weather_data, top_n=3):

    model, encoder = load_crop_models()

    values = {
        "N": soil_data["N"],
        "P": soil_data["P"],
        "K": soil_data["K"],
        "temperature": weather_data["temperature"],
        "humidity": weather_data["humidity"],
        "ph": soil_data["ph"],
        "rainfall": weather_data["rainfall"]
    }

    if hasattr(model, "feature_names_in_"):

        columns = list(model.feature_names_in_)

        input_data = pd.DataFrame(
            [[values[col] for col in columns]],
            columns=columns
        )

    else:

        input_data = np.array([
            [values[col] for col in FEATURES]
        ])

    probabilities = model.predict_proba(
        input_data
    )[0]

    top_indices = np.argsort(
        probabilities
    )[::-1][:top_n]

    results = []

    for index in top_indices:

        label = model.classes_[index]

        if isinstance(label, (int, np.integer)):

            crop = encoder.inverse_transform(
                [int(label)]
            )[0]

        else:

            crop = str(label)

        results.append({
            "crop": str(crop).title(),
            "confidence": round(
                float(probabilities[index]) * 100,
                2
            )
        })

    return results


def recommend_crops(soil_data, weather_data):

    return predict_crops(
        soil_data,
        weather_data,
        top_n=3
    )
