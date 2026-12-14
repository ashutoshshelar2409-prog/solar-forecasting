
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"

PLANT_IDS = {1: 4135001, 2: 4136001}


def plant_argument() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--plant", type=int, choices=PLANT_IDS, default=1)
    return parser.parse_args().plant


def check_plant(plant: int, frame: pd.DataFrame | None = None):
    if plant not in PLANT_IDS:
        raise ValueError(f"Unknown plant {plant}")
    if frame is not None and frame.attrs.get("plant") != plant:
        raise ValueError(f"Expected data from preprocess_data({plant})")


def model_path(plant: int, filename: str) -> Path:
    check_plant(plant)
    # Keep the original Plant 1 checkpoint names for compatibility.
    prefix = "" if plant == 1 else f"plant_{plant}_"
    return PROJECT_ROOT / "models" / (prefix + filename)


# --------------------------------------------------
# 2. REQUIRED COLUMNS
# --------------------------------------------------

GENERATION_COLUMNS = [
    "DATE_TIME",
    "PLANT_ID",
    "SOURCE_KEY",
    "AC_POWER",
    "DC_POWER",
    "DAILY_YIELD",
    "TOTAL_YIELD",
]

WEATHER_COLUMNS = [
    "DATE_TIME",
    "PLANT_ID",
    "SOURCE_KEY",
    "AMBIENT_TEMPERATURE",
    "MODULE_TEMPERATURE",
    "IRRADIATION",
]


# --------------------------------------------------
# 3. DATE VALIDATION
# --------------------------------------------------

def parse_datetime(df, dataset_name, date_format):
    """Convert DATE_TIME into pandas datetime format."""

    df["DATE_TIME"] = pd.to_datetime(
        df["DATE_TIME"],
        format=date_format,
        errors="coerce",
    )

    invalid_dates = df["DATE_TIME"].isna().sum()

    if invalid_dates > 0:
        raise ValueError(
            f"{dataset_name} contains {invalid_dates} invalid DATE_TIME values."
        )

    return df


# --------------------------------------------------
# 4. LOAD GENERATION DATA
# --------------------------------------------------

def load_generation_data(plant: int = 1):
    """Load solar power generation data from CSV."""

    check_plant(plant)
    path = DATASET_DIR / f"Plant_{plant}_Generation_Data.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Generation dataset not found: {path}"
        )

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("Generation dataset is empty.")

    missing_columns = [
        col for col in GENERATION_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in generation dataset: {missing_columns}"
        )

    if not df["PLANT_ID"].eq(PLANT_IDS[plant]).all():
        raise ValueError(f"Unexpected PLANT_ID in {path.name}")

    df = parse_datetime(
        df,
        "Generation dataset",
        "%d-%m-%Y %H:%M" if plant == 1 else "%Y-%m-%d %H:%M:%S",
    )

    print("Generation dataset loaded successfully.")

    return df


# --------------------------------------------------
# 5. LOAD WEATHER DATA
# --------------------------------------------------

def load_weather_data(plant: int = 1):
    """Load solar plant weather sensor data from CSV."""

    check_plant(plant)
    path = DATASET_DIR / f"Plant_{plant}_Weather_Sensor_Data.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Weather dataset not found: {path}"
        )

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("Weather dataset is empty.")

    missing_columns = [
        col for col in WEATHER_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in weather dataset: {missing_columns}"
        )

    if not df["PLANT_ID"].eq(PLANT_IDS[plant]).all():
        raise ValueError(f"Unexpected PLANT_ID in {path.name}")

    df = parse_datetime(
        df,
        "Weather dataset",
        "%Y-%m-%d %H:%M:%S",
    )

    print("Weather dataset loaded successfully.")

    return df


# --------------------------------------------------
# 6. LOAD BOTH DATASETS
# --------------------------------------------------

def load_all_data(plant: int = 1):
    """Load and return generation and weather datasets."""

    generation_df = load_generation_data(plant)
    weather_df = load_weather_data(plant)

    return generation_df, weather_df


# --------------------------------------------------
# 7. DISPLAY DATASET INFORMATION
# --------------------------------------------------

def display_dataset_info(generation_df, weather_df):

    print("\n========== GENERATION DATA ==========")

    print("Shape:", generation_df.shape)
    print("\nColumns:")
    print(generation_df.columns.tolist())

    print("\nFirst five records:")
    print(generation_df.head())

    print("\nMissing values:")
    print(generation_df.isnull().sum())

    print("\nDate range:")
    print(
        generation_df["DATE_TIME"].min(),
        "to",
        generation_df["DATE_TIME"].max(),
    )

    print("\n========== WEATHER DATA ==========")

    print("Shape:", weather_df.shape)
    print("\nColumns:")
    print(weather_df.columns.tolist())

    print("\nFirst five records:")
    print(weather_df.head())

    print("\nMissing values:")
    print(weather_df.isnull().sum())

    print("\nDate range:")
    print(
        weather_df["DATE_TIME"].min(),
        "to",
        weather_df["DATE_TIME"].max(),
    )


# --------------------------------------------------
# 8. MAIN
# --------------------------------------------------

if __name__ == "__main__":

    generation_df, weather_df = load_all_data(plant_argument())

    display_dataset_info(generation_df, weather_df)
