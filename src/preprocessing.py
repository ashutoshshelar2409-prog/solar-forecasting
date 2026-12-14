
import pandas as pd

if __package__:
    from src.load_data import load_all_data, plant_argument
else:
    from load_data import load_all_data, plant_argument


# ============================================================
# 1. AGGREGATE GENERATION DATA
# ============================================================

def aggregate_generation(generation_df):
    """
    Combine generation readings from all inverters
    into total plant-level generation for each timestamp.
    """

    generation_grouped = (
        generation_df.groupby("DATE_TIME")
        .agg(
            AC_POWER=("AC_POWER", "sum"),
            DC_POWER=("DC_POWER", "sum"),
            INVERTER_COUNT=("SOURCE_KEY", "nunique"),
        )
        .reset_index()
    )

    print("\nGeneration aggregation completed.")
    print("Unique timestamps:", len(generation_grouped))

    return generation_grouped


# ============================================================
# 2. PREPARE WEATHER DATA
# ============================================================

def prepare_weather(weather_df):
    """
    Aggregate weather readings for each timestamp.
    Mean values are used because the dataset has
    one weather sensor source.
    """

    weather_grouped = (
        weather_df.groupby("DATE_TIME")
        .agg(
            AMBIENT_TEMPERATURE=("AMBIENT_TEMPERATURE", "mean"),
            MODULE_TEMPERATURE=("MODULE_TEMPERATURE", "mean"),
            IRRADIATION=("IRRADIATION", "mean"),
        )
        .reset_index()
    )

    print("\nWeather preparation completed.")
    print("Unique timestamps:", len(weather_grouped))

    return weather_grouped


# ============================================================
# 3. MERGE GENERATION AND WEATHER DATA
# ============================================================

def merge_datasets(generation_grouped, weather_grouped):
    """
    Merge generation and weather data using DATE_TIME.

    Left join preserves all generation timestamps.
    """

    merged_df = pd.merge(
        generation_grouped,
        weather_grouped,
        on="DATE_TIME",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    matched = (merged_df["_merge"] == "both").sum()
    unmatched = (merged_df["_merge"] == "left_only").sum()

    print("\n========== MERGE REPORT ==========")
    print("Total generation timestamps:", len(merged_df))
    print("Matched weather timestamps:", matched)
    print("Unmatched weather timestamps:", unmatched)

    merged_df = merged_df.drop(columns=["_merge"])

    return merged_df


# ============================================================
# 4. CONVERT 15-MINUTE DATA INTO HOURLY DATA
# ============================================================

def create_hourly_dataset(merged_df):
    """
    Convert 15-minute readings into hourly averages.

    Four readings are expected in each complete hour.
    """

    merged_df = (
        merged_df.copy()
        .set_index("DATE_TIME")
        .sort_index()
    )

    hourly_df = (
        merged_df.resample("1h")
        .agg(
            AC_POWER=("AC_POWER", "mean"),
            DC_POWER=("DC_POWER", "mean"),
            AMBIENT_TEMPERATURE=("AMBIENT_TEMPERATURE", "mean"),
            MODULE_TEMPERATURE=("MODULE_TEMPERATURE", "mean"),
            IRRADIATION=("IRRADIATION", "mean"),
            READING_COUNT=("AC_POWER", "count"),
            WEATHER_READING_COUNT=("IRRADIATION", "count"),
        )
    )

    hourly_df = hourly_df.reset_index()

    print("\nHourly aggregation completed.")
    print("Hourly dataset shape:", hourly_df.shape)

    return hourly_df


# ============================================================
# 5. VALIDATE HOURLY DATA
# ============================================================

def validate_hourly_data(hourly_df):
    """
    Inspect hourly data before cleaning.
    """

    print("\n========== HOURLY DATA VALIDATION ==========")

    print("\nDataset shape:")
    print(hourly_df.shape)

    print("\nFirst five rows:")
    print(hourly_df.head())

    print("\nMissing values:")
    print(hourly_df.isnull().sum())

    print("\nGeneration reading count distribution:")
    print(hourly_df["READING_COUNT"].value_counts().sort_index())

    print("\nWeather reading count distribution:")
    print(
        hourly_df["WEATHER_READING_COUNT"]
        .value_counts()
        .sort_index()
    )

    print("\nDate range:")
    print("Start:", hourly_df["DATE_TIME"].min())
    print("End:", hourly_df["DATE_TIME"].max())

    print("\nDuplicate timestamps:")
    print(hourly_df["DATE_TIME"].duplicated().sum())

    incomplete_df = hourly_df[
        (hourly_df["READING_COUNT"] < 4)
        | (hourly_df["WEATHER_READING_COUNT"] < 4)
    ]

    print("\nIncomplete hourly records:", len(incomplete_df))

    if not incomplete_df.empty:
        print("\nIncomplete hour details:")
        print(
            incomplete_df[
                [
                    "DATE_TIME",
                    "AC_POWER",
                    "IRRADIATION",
                    "READING_COUNT",
                    "WEATHER_READING_COUNT",
                ]
            ].to_string(index=False)
        )


# ============================================================
# 6. CLEAN HOURLY DATA
# ============================================================

def clean_hourly_data(hourly_df):
    """
    Keep only hours containing all four generation
    readings and all four weather readings.

    Incomplete hours are removed instead of filling
    missing values with artificial data.
    """

    original_count = len(hourly_df)

    clean_df = hourly_df[
        (hourly_df["READING_COUNT"] == 4)
        & (hourly_df["WEATHER_READING_COUNT"] == 4)
    ].copy()

    clean_df = (
        clean_df
        .sort_values("DATE_TIME")
        .reset_index(drop=True)
    )

    removed_count = original_count - len(clean_df)

    print("\n========== DATA CLEANING REPORT ==========")

    print("Original hourly records:", original_count)
    print("Clean hourly records:", len(clean_df))
    print("Removed incomplete records:", removed_count)

    print("\nRemaining missing values:")
    print(clean_df.isnull().sum())

    print("\nClean dataset shape:", clean_df.shape)

    return clean_df


# ============================================================
# 7. COMPLETE PREPROCESSING PIPELINE
# ============================================================

def preprocess_data(plant: int = 1):

    # Load original CSV files
    generation_df, weather_df = load_all_data(plant)

    # Aggregate inverter-level generation
    generation_grouped = aggregate_generation(generation_df)

    # Prepare weather readings
    weather_grouped = prepare_weather(weather_df)

    # Merge generation and weather
    merged_df = merge_datasets(
        generation_grouped,
        weather_grouped,
    )

    # Convert 15-minute readings to hourly data
    hourly_df = create_hourly_dataset(merged_df)

    # Validate hourly data
    validate_hourly_data(hourly_df)

    # Remove incomplete hours
    clean_df = clean_hourly_data(hourly_df)
    clean_df.attrs["plant"] = plant

    return clean_df


# ============================================================
# 8. EXECUTION
# ============================================================

if __name__ == "__main__":

    clean_df = preprocess_data(plant_argument())

    print("\nPreprocessing pipeline completed successfully.")

    print("\nFinal dataset preview:")
    print(clean_df.head())

    print("\nFinal dataset information:")
    print(clean_df.info())
