from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from load_data import check_plant, model_path, plant_argument
from preprocessing import preprocess_data  # noqa: E402

MODELS_DIR = PROJECT_ROOT / "models"
RF_FEATURES = [
    "HOUR_SIN",
    "HOUR_COS",
    "DAY_OF_WEEK",
    "AC_POWER_LAG_24H",
]
TARGET_COL = "AC_POWER"


def build_rf_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Create leakage-safe time features and timestamp-based 24-hour AC_POWER lag."""
    model_df = df[["DATE_TIME", "AC_POWER"]].sort_values("DATE_TIME").copy()
    model_df["HOUR"] = model_df["DATE_TIME"].dt.hour
    model_df["DAY_OF_WEEK"] = model_df["DATE_TIME"].dt.day_of_week
    model_df["HOUR_SIN"] = np.sin(2 * np.pi * model_df["HOUR"] / 24)
    model_df["HOUR_COS"] = np.cos(2 * np.pi * model_df["HOUR"] / 24)

    lag_data = df[["DATE_TIME", "AC_POWER"]].copy()
    lag_data["DATE_TIME"] = lag_data["DATE_TIME"] + pd.Timedelta(hours=24)
    lag_data = lag_data.rename(columns={"AC_POWER": "AC_POWER_LAG_24H"})

    model_df = model_df.merge(
        lag_data,
        on="DATE_TIME",
        how="left",
        validate="one_to_one",
    )

    return model_df.dropna(subset=["AC_POWER_LAG_24H"]).reset_index(drop=True)


def train_random_forest(clean_df: pd.DataFrame | None = None, *, plant: int = 1):
    """Train RandomForestRegressor chronologically and save artifact to models/."""
    if clean_df is None:
        clean_df = preprocess_data(plant)
    check_plant(plant, clean_df)
    rf_model_path = model_path(plant, "rf_model.joblib")

    rf_df = build_rf_dataset(clean_df)
    X = rf_df[RF_FEATURES]
    y = rf_df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False
    )

    train_dates = rf_df.loc[X_train.index, "DATE_TIME"]
    test_dates = rf_df.loc[X_test.index, "DATE_TIME"]

    rf_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)
    y_pred = rf_model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
    r2 = r2_score(y_test, y_pred)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(rf_model, rf_model_path)

    print("\n========== RANDOM FOREST TRAINING ==========")
    print(f"Train shape: {X_train.shape} | {train_dates.min()} to {train_dates.max()}")
    print(f"Test shape:  {X_test.shape} | {test_dates.min()} to {test_dates.max()}")
    print(f"Test MAE:  {mae:.2f}")
    print(f"Test RMSE: {rmse:.2f}")
    print(f"Test R2:   {r2:.4f}")
    print(f"Saved model to: {rf_model_path}")

    return rf_model


if __name__ == "__main__":
    train_random_forest(plant=plant_argument())
