
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"

GENERATION_FILE = DATASET_DIR / "Plant_1_Generation_Data.csv"
WEATHER_FILE = DATASET_DIR / "Plant_1_Weather_Sensor_Data.csv"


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

def load_generation_data():
    """Load solar power generation data from CSV."""

    if not GENERATION_FILE.exists():
        raise FileNotFoundError(
            f"Generation dataset not found: {GENERATION_FILE}"
        )

    df = pd.read_csv(GENERATION_FILE)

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

    df = parse_datetime(
        df,
        "Generation dataset",
        "%d-%m-%Y %H:%M",
    )

    print("Generation dataset loaded successfully.")

    return df


# --------------------------------------------------
# 5. LOAD WEATHER DATA
# --------------------------------------------------

def load_weather_data():
    """Load solar plant weather sensor data from CSV."""

    if not WEATHER_FILE.exists():
        raise FileNotFoundError(
            f"Weather dataset not found: {WEATHER_FILE}"
        )

    df = pd.read_csv(WEATHER_FILE)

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

def load_all_data():
    """Load and return generation and weather datasets."""

    generation_df = load_generation_data()
    weather_df = load_weather_data()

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

    generation_df, weather_df = load_all_data()

    display_dataset_info(generation_df, weather_df)
