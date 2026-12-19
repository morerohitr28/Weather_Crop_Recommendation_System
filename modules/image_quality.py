
import cv2
import pickle
import numpy as np

from pathlib import Path
from functools import lru_cache

from utils.soil_features import extract_from_bytes


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

BINARY_MODEL_PATH = (
    MODEL_DIR / "soil_binary_model.pkl"
)

SOIL_TYPE_MODEL_PATH = (
    MODEL_DIR / "soil_type_model.pkl"
)

ALLOWED_EXTENSIONS = (
    ".jpg", ".jpeg", ".png", ".webp"
)

SOIL_TYPES = [
    "sandy",
    "clay",
    "loamy",
    "silty",
    "black",
    "red"
]


@lru_cache(maxsize=2)
def load_model(model_name):

    if model_name == "binary":

        model_path = BINARY_MODEL_PATH

    elif model_name == "soil_type":

        model_path = SOIL_TYPE_MODEL_PATH

    else:

        raise ValueError("Invalid model name")

    if not model_path.exists():

        raise FileNotFoundError(
            f"Model not found: {model_path}"
        )

    with open(model_path, "rb") as file:

        return pickle.load(file)


def check_image_quality(image_bytes):

    if not image_bytes:

        return False, "Empty image file"

    try:

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if image is None:

            return False, "Invalid image file"

        height, width = image.shape[:2]

        if width < 50 or height < 50:

            return False, "Image resolution is too low"

        return True, "Image quality accepted"

    except Exception as e:

        return False, str(e)


def extract_image_features(image_bytes):

    features = extract_from_bytes(image_bytes)

    return features.reshape(1, -1)


def validate_soil_image(filename, image_bytes):

    if not filename.lower().endswith(
        ALLOWED_EXTENSIONS
    ):

        return {
            "success": False,
            "valid": False,
            "message": "Unsupported image format"
        }

    quality, message = check_image_quality(
        image_bytes
    )

    if not quality:

        return {
            "success": False,
            "valid": False,
            "message": message
        }

    try:

        model = load_model("binary")

        features = extract_image_features(
            image_bytes
        )

        prediction = int(
            model.predict(features)[0]
        )

        if prediction != 1:

            return {
                "success": False,
                "valid": False,
                "message": (
                    "Incorrect image! "
                    "Please upload a soil image only."
                )
            }

        return {
            "success": True,
            "valid": True,
            "message": "Valid soil image detected"
        }

    except Exception as e:

        return {
            "success": False,
            "valid": False,
            "message": str(e)
        }


def predict_soil_type(image_bytes):

    try:

        model = load_model("soil_type")

        features = extract_image_features(
            image_bytes
        )

        prediction = int(
            model.predict(features)[0]
        )

        probabilities = model.predict_proba(
            features
        )[0]

        class_index = list(
            model.classes_
        ).index(prediction)

        confidence = float(
            probabilities[class_index]
        )

        soil_type = SOIL_TYPES[prediction]

        return {
            "success": True,
            "soil_type": soil_type,
            "confidence": confidence
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


def analyze_soil_image(filename, image_bytes):

    validation = validate_soil_image(
        filename,
        image_bytes
    )

    if not validation["valid"]:

        return validation

    result = predict_soil_type(image_bytes)

    if not result["success"]:

        return {
            "success": False,
            "valid": True,
            "message": result["message"]
        }

    return {
        "success": True,
        "valid": True,
        "predicted_soil_type": result["soil_type"],
        "confidence": result["confidence"],
        "message": "Soil analysis completed successfully"
    }


def get_soil_types():

    return SOIL_TYPES.copy()
