
import pandas as pd

from pathlib import Path
from modules.image_quality import analyze_soil_image


ROOT = Path(__file__).resolve().parent.parent

SOIL_DATA_PATH = ROOT / "data" / "soil_parameters.csv"

SOIL_TYPES = [
    "sandy",
    "clay",
    "loamy",
    "silty",
    "black",
    "red"
]


def analyze_uploaded_soil(filename, image_bytes):

    return analyze_soil_image(filename, image_bytes)


def analyze_soil(filename, image_bytes):

    return analyze_uploaded_soil(filename, image_bytes)


def get_available_soil_types():

    return SOIL_TYPES.copy()


def confirm_soil_type(predicted_type, selected_type):

    selected_type = selected_type.lower().strip()

    if selected_type not in SOIL_TYPES:
        raise ValueError("Invalid soil type")

    return selected_type


def get_soil_parameters(soil_type):

    soil_type = soil_type.lower().strip()

    if not SOIL_DATA_PATH.exists():
        raise FileNotFoundError(
            "soil_parameters.csv not found"
        )

    df = pd.read_csv(SOIL_DATA_PATH)

    result = df[
        df["soil_type"].str.lower() == soil_type
    ]

    if result.empty:
        raise ValueError(
            f"No parameters found for {soil_type}"
        )

    row = result.iloc[0]

    return {
        "soil_type": soil_type,
        "N": float(row["N"]),
        "P": float(row["P"]),
        "K": float(row["K"]),
        "ph": float(row["ph"]),
        "source": "Demonstration reference estimates"
    }


def get_soil_information(soil_type):

    descriptions = {
        "black": "Dark soil with good moisture retention.",
        "red": "Soil commonly coloured by iron oxides.",
        "sandy": "Coarse soil with rapid drainage.",
        "clay": "Fine-textured soil with high water retention.",
        "loamy": "Mixture of sand, silt and clay.",
        "silty": "Fine soil with relatively good moisture retention."
    }

    soil_type = soil_type.lower().strip()

    return {
        "name": soil_type.title() + " Soil",
        "description": descriptions.get(
            soil_type, "Unknown soil type"
        )
    }


def prepare_soil_data(soil_type):

    parameters = get_soil_parameters(soil_type)
    information = get_soil_information(soil_type)

    return {
        **parameters,
        "soil_name": information["name"],
        "description": information["description"],
        "confirmed": True
    }
