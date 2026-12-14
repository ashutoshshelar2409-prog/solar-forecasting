from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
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
    SPLIT_TIME,
    SolarLSTM,
    WINDOW_SIZE,
    build_lstm_windows,
)
from train_rf import RF_FEATURES, RF_MODEL_PATH, TARGET_COL, build_rf_dataset  # noqa: E402


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray, label: str) -> dict:
    """Compute overall and daytime (y_true > 0) MAE, RMSE, R2, and WAPE-based accuracy %."""
    yt = np.asarray(y_true).ravel()
    yh = np.asarray(y_pred).ravel()
    day_mask = yt > 0

    mae = float(mean_absolute_error(yt, yh))
    total_actual = float(np.sum(np.abs(yt)))
    wape_pct = (100.0 * float(np.sum(np.abs(yt - yh))) / total_actual) if total_actual > 0 else 0.0
    accuracy_pct = max(0.0, 100.0 - wape_pct)

    return {
        "Model": label,
        "Overall MAE": round(mae, 2),
        "Overall RMSE": round(float(np.sqrt(mean_squared_error(yt, yh))), 2),
        "Overall R2": round(float(r2_score(yt, yh)), 4),
        "WAPE (%)": round(wape_pct, 2),
        "Accuracy (100-WAPE %)": round(accuracy_pct, 2),
        "Daytime MAE": round(float(mean_absolute_error(yt[day_mask], yh[day_mask])), 2),
        "Daytime RMSE": round(float(np.sqrt(mean_squared_error(yt[day_mask], yh[day_mask]))), 2),
    }


def _build_rf_window_predictions(rf_model, clean_df: pd.DataFrame, meta_test: pd.DataFrame) -> np.ndarray:
    """Align RF predictions onto the exact (N_windows, 24) target timestamps of LSTM test windows."""
    rf_df = build_rf_dataset(clean_df)
    rf_df["RF_PRED"] = rf_model.predict(rf_df[RF_FEATURES])
    rf_lookup = rf_df.set_index("DATE_TIME")["RF_PRED"]

    rf_matrix = np.empty((len(meta_test), HORIZON), dtype=np.float32)
    for row_idx, start_ts in enumerate(meta_test["target_start"]):
        target_times = [start_ts + pd.Timedelta(hours=h) for h in range(HORIZON)]
        rf_matrix[row_idx, :] = rf_lookup.loc[target_times].values
    return rf_matrix


def evaluate_all(clean_df: pd.DataFrame | None = None):
    """Evaluate RF and Direct 24h LSTM, including fair same-date comparisons."""
    if clean_df is None:
        clean_df = preprocess_data()

    # 1. Load models
    rf_model = joblib.load(RF_MODEL_PATH)
    checkpoint = torch.load(LSTM_MODEL_PATH, map_location="cpu", weights_only=True)
    scalers = joblib.load(LSTM_SCALERS_PATH)

    lstm_model = SolarLSTM(**checkpoint["model_config"])
    lstm_model.load_state_dict(checkpoint["model_state_dict"])
    lstm_model.eval()

    # 2. Original RF 1-step-ahead test split (146 rows: 2020-06-11 21:00 to 2020-06-17 23:00)
    rf_df = build_rf_dataset(clean_df)
    X_rf = rf_df[RF_FEATURES]
    y_rf = rf_df[TARGET_COL]
    _, X_rf_test, _, y_rf_test = train_test_split(X_rf, y_rf, test_size=0.2, shuffle=False)
    rf_pred_1step = rf_model.predict(X_rf_test)
    rf_persist_1step = X_rf_test["AC_POWER_LAG_24H"].values

    rf_protocol_df = pd.DataFrame([
        compute_regression_metrics(y_rf_test.values, rf_persist_1step, "Persistence (1-step RF protocol)"),
        compute_regression_metrics(y_rf_test.values, rf_pred_1step, "Random Forest (1-step protocol)"),
    ])

    # 3. Direct 24-hour test windows (106 windows: target_start >= 2020-06-11 21:00)
    X_all, y_all, meta_df = build_lstm_windows(clean_df, WINDOW_SIZE, HORIZON)
    test_mask = meta_df["target_start"] >= SPLIT_TIME
    X_test_raw = X_all[test_mask]
    y_test_raw = y_all[test_mask]
    meta_test = meta_df[test_mask].reset_index(drop=True)

    n_features = len(LSTM_FEATURES)
    X_test_scaled = scalers["x_scaler"].transform(
        X_test_raw.reshape(-1, n_features)
    ).reshape(X_test_raw.shape)

    with torch.no_grad():
        y_pred_scaled = lstm_model(torch.tensor(X_test_scaled, dtype=torch.float32)).numpy()

    y_lstm_raw = scalers["y_scaler"].inverse_transform(
        y_pred_scaled.reshape(-1, 1)
    ).reshape(y_test_raw.shape)
    y_lstm_clipped = np.clip(y_lstm_raw, 0.0, None)

    ac_idx = LSTM_FEATURES.index("AC_POWER")
    y_persist_24h = X_test_raw[:, :, ac_idx]
    y_rf_24h = _build_rf_window_predictions(rf_model, clean_df, meta_test)

    fair_106_df = pd.DataFrame([
        compute_regression_metrics(y_test_raw, y_persist_24h, "Persistence (24h)"),
        compute_regression_metrics(y_test_raw, y_rf_24h, "Random Forest (aligned 24h)"),
        compute_regression_metrics(y_test_raw, y_lstm_raw, "LSTM Direct 24h (raw)"),
        compute_regression_metrics(y_test_raw, y_lstm_clipped, "LSTM Direct 24h (clipped >= 0)"),
    ])

    # 4. Non-overlapping full calendar days (00:00 to 23:00): 2020-06-12 through 2020-06-16 (5 days = 120 hours)
    daily_mask = meta_test["target_start"].dt.hour == 0
    y_daily_true = y_test_raw[daily_mask]
    y_daily_persist = y_persist_24h[daily_mask]
    y_daily_rf = y_rf_24h[daily_mask]
    y_daily_lstm_raw = y_lstm_raw[daily_mask]
    y_daily_lstm_clipped = y_lstm_clipped[daily_mask]

    fair_daily_df = pd.DataFrame([
        compute_regression_metrics(y_daily_true, y_daily_persist, "Persistence (5 full days)"),
        compute_regression_metrics(y_daily_true, y_daily_rf, "Random Forest (5 full days)"),
        compute_regression_metrics(y_daily_true, y_daily_lstm_raw, "LSTM Direct 24h raw (5 full days)"),
        compute_regression_metrics(y_daily_true, y_daily_lstm_clipped, "LSTM Direct 24h clipped (5 full days)"),
    ])

    print("\n========== PROTOCOL 1: ORIGINAL RF 1-STEP SPLIT (146 ROWS) ==========")
    print(rf_protocol_df.to_string(index=False))

    print("\n========== FAIR COMPARISON A: ALL 106 TEST WINDOWS (2544 WINDOW-HOURS) ==========")
    print(fair_106_df.to_string(index=False))

    daily_dates = meta_test.loc[daily_mask, "target_start"].dt.strftime("%Y-%m-%d").tolist()
    print(f"\n========== FAIR COMPARISON B: {len(daily_dates)} NON-OVERLAPPING FULL DAYS ({', '.join(daily_dates)}) ==========")
    print(fair_daily_df.to_string(index=False))

    return rf_protocol_df, fair_106_df, fair_daily_df


if __name__ == "__main__":
    evaluate_all()
