from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
import torch

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from preprocessing import preprocess_data  # noqa: E402
from train_lstm import (  # noqa: E402
    HORIZON,
    LSTM_FEATURES,
    LSTM_MODEL_PATH,
    LSTM_SCALERS_PATH,
    SolarLSTM,
    WINDOW_SIZE,
    add_lstm_time_features,
)
from train_rf import RF_FEATURES, RF_MODEL_PATH, build_rf_dataset  # noqa: E402


def predict_rf(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Generate 1-step-ahead Random Forest predictions for all rows with valid 24h lag."""
    rf_model = joblib.load(RF_MODEL_PATH)
    rf_df = build_rf_dataset(clean_df)
    preds = rf_model.predict(rf_df[RF_FEATURES])
    return pd.DataFrame({
        "DATE_TIME": rf_df["DATE_TIME"],
        "ACTUAL_AC_POWER": rf_df["AC_POWER"],
        "RF_PRED_AC_POWER": preds,
    })


def predict_lstm_next_24h(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Predict the next 24 hourly AC_POWER values from the most recent continuous 24h window."""
    lstm_df = add_lstm_time_features(clean_df)
    eligible_groups = [
        group_df
        for _, group_df in lstm_df.groupby("SEQUENCE_GROUP")
        if len(group_df) >= WINDOW_SIZE
    ]

    if not eligible_groups:
        raise ValueError(
            f"No continuous hourly group has at least {WINDOW_SIZE} hours."
        )

    window_df = eligible_groups[-1].tail(WINDOW_SIZE)
    X_window = window_df[LSTM_FEATURES].values.astype(np.float32)[np.newaxis, :, :]

    checkpoint = torch.load(LSTM_MODEL_PATH, map_location="cpu", weights_only=True)
    scalers = joblib.load(LSTM_SCALERS_PATH)

    model = SolarLSTM(**checkpoint["model_config"])
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    X_scaled = scalers["x_scaler"].transform(
        X_window.reshape(-1, len(LSTM_FEATURES))
    ).reshape(X_window.shape)

    with torch.no_grad():
        y_pred_scaled = model(torch.tensor(X_scaled, dtype=torch.float32)).numpy()

    y_pred = scalers["y_scaler"].inverse_transform(
        y_pred_scaled.reshape(-1, 1)
    ).ravel()
    y_pred_clipped = np.clip(y_pred, 0.0, None)

    last_ts = window_df["DATE_TIME"].iloc[-1]
    future_times = [last_ts + pd.Timedelta(hours=h) for h in range(1, HORIZON + 1)]

    return pd.DataFrame({
        "DATE_TIME": future_times,
        "PREDICTED_AC_POWER": y_pred_clipped,
    })


if __name__ == "__main__":
    df = preprocess_data()
    forecast_df = predict_lstm_next_24h(df)
    print("\n========== NEXT 24-HOUR LSTM FORECAST ==========")
    print(forecast_df.to_string(index=False))
