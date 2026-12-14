from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from load_data import check_plant, model_path, plant_argument
from preprocessing import preprocess_data  # noqa: E402

MODELS_DIR = PROJECT_ROOT / "models"
LSTM_FEATURES = [
    "AC_POWER",
    "IRRADIATION",
    "AMBIENT_TEMPERATURE",
    "MODULE_TEMPERATURE",
    "HOUR_SIN",
    "HOUR_COS",
    "DAY_OF_WEEK",
]
TARGET_COL = "AC_POWER"
WINDOW_SIZE = 24
HORIZON = 24
SPLIT_TIME = pd.Timestamp("2020-06-11 21:00:00")


class SolarLSTM(nn.Module):
    """Direct multi-step LSTM for 24-hour hourly AC_POWER forecasting."""

    def __init__(
        self,
        input_size: int = len(LSTM_FEATURES),
        hidden_size: int = 64,
        num_layers: int = 2,
        horizon: int = HORIZON,
        dropout: float = 0.2,
    ):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_size, 64),
            nn.ReLU(),
            nn.Linear(64, horizon),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :])


def add_lstm_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """Sort by DATE_TIME, add cyclical time features, and assign continuous sequence groups."""
    lstm_df = df.sort_values("DATE_TIME").reset_index(drop=True).copy()
    lstm_df["HOUR"] = lstm_df["DATE_TIME"].dt.hour
    lstm_df["DAY_OF_WEEK"] = lstm_df["DATE_TIME"].dt.day_of_week
    lstm_df["HOUR_SIN"] = np.sin(2 * np.pi * lstm_df["HOUR"] / 24)
    lstm_df["HOUR_COS"] = np.cos(2 * np.pi * lstm_df["HOUR"] / 24)

    time_diff = lstm_df["DATE_TIME"].diff()
    lstm_df["SEQUENCE_GROUP"] = (~(time_diff == pd.Timedelta(hours=1))).cumsum()
    return lstm_df


def build_lstm_windows(
    df: pd.DataFrame,
    window_size: int = WINDOW_SIZE,
    horizon: int = HORIZON,
):
    """Build sliding (X, y) windows strictly inside continuous hourly groups."""
    lstm_df = add_lstm_time_features(df)
    X_all, y_all, meta = [], [], []

    for _, group_df in lstm_df.groupby("SEQUENCE_GROUP"):
        if len(group_df) < window_size + horizon:
            continue
        feat_vals = group_df[LSTM_FEATURES].values
        targ_vals = group_df[TARGET_COL].values
        times = group_df["DATE_TIME"].values
        for i in range(len(group_df) - window_size - horizon + 1):
            X_all.append(feat_vals[i : i + window_size])
            y_all.append(targ_vals[i + window_size : i + window_size + horizon])
            meta.append(
                (
                    pd.Timestamp(times[i]),
                    pd.Timestamp(times[i + window_size]),
                    pd.Timestamp(times[i + window_size + horizon - 1]),
                )
            )

    return (
        np.array(X_all, dtype=np.float32),
        np.array(y_all, dtype=np.float32),
        pd.DataFrame(meta, columns=["input_start", "target_start", "target_end"]),
    )


def train_lstm(clean_df: pd.DataFrame | None = None, epochs: int = 80, *, plant: int = 1):
    """Train Direct 24-hour SolarLSTM with leakage-safe splits and save artifacts."""
    np.random.seed(42)
    torch.manual_seed(42)

    if clean_df is None:
        clean_df = preprocess_data(plant)
    check_plant(plant, clean_df)
    lstm_model_path = model_path(plant, "lstm_model.pth")
    lstm_scalers_path = model_path(plant, "lstm_scalers.joblib")

    X_all, y_all, meta_df = build_lstm_windows(clean_df, WINDOW_SIZE, HORIZON)

    train_mask = meta_df["target_end"] < SPLIT_TIME
    test_mask = meta_df["target_start"] >= SPLIT_TIME

    X_train_full, y_train_full = X_all[train_mask], y_all[train_mask]
    meta_train = meta_df[train_mask].reset_index(drop=True)

    val_cutoff = meta_train["target_start"].iloc[int(len(meta_train) * 0.85)]
    subtrain_mask = meta_train["target_end"] < val_cutoff
    val_mask = meta_train["target_start"] >= val_cutoff

    X_subtrain_raw, y_subtrain_raw = X_train_full[subtrain_mask], y_train_full[subtrain_mask]
    X_val_raw, y_val_raw = X_train_full[val_mask], y_train_full[val_mask]

    n_features = len(LSTM_FEATURES)
    x_scaler = StandardScaler()
    y_scaler = StandardScaler()

    X_subtrain_scaled = x_scaler.fit_transform(
        X_subtrain_raw.reshape(-1, n_features)
    ).reshape(X_subtrain_raw.shape)
    X_val_scaled = x_scaler.transform(
        X_val_raw.reshape(-1, n_features)
    ).reshape(X_val_raw.shape)

    y_subtrain_scaled = y_scaler.fit_transform(
        y_subtrain_raw.reshape(-1, 1)
    ).reshape(y_subtrain_raw.shape)
    y_val_scaled = y_scaler.transform(
        y_val_raw.reshape(-1, 1)
    ).reshape(y_val_raw.shape)

    train_loader = DataLoader(
        TensorDataset(torch.tensor(X_subtrain_scaled), torch.tensor(y_subtrain_scaled)),
        batch_size=32,
        shuffle=False,
    )

    device = torch.device("cpu")
    model_config = {
        "input_size": n_features,
        "hidden_size": 64,
        "num_layers": 2,
        "horizon": HORIZON,
        "dropout": 0.2,
    }
    model = SolarLSTM(**model_config).to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)

    X_val_t = torch.tensor(X_val_scaled, device=device)
    y_val_t = torch.tensor(y_val_scaled, device=device)

    best_val_loss = float("inf")
    best_state = None

    for epoch in range(1, epochs + 1):
        model.train()
        batch_losses = []
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad()
            loss = criterion(model(xb), yb)
            loss.backward()
            optimizer.step()
            batch_losses.append(loss.item())

        model.eval()
        with torch.no_grad():
            val_loss = criterion(model(X_val_t), y_val_t).item()

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_state = {k: v.clone() for k, v in model.state_dict().items()}

        if epoch % 20 == 0:
            print(
                f"Epoch {epoch:02d} | Train MSE: {np.mean(batch_losses):.4f} | Val MSE: {val_loss:.4f}"
            )

    if best_state is None:
        raise RuntimeError("No valid validation checkpoint. Check epochs and training data.")
    model.load_state_dict(best_state)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    torch.save(
        {"model_state_dict": model.state_dict(), "model_config": model_config},
        lstm_model_path,
    )
    joblib.dump(
        {
            "x_scaler": x_scaler,
            "y_scaler": y_scaler,
            "feature_cols": LSTM_FEATURES,
            "window_size": WINDOW_SIZE,
            "horizon": HORIZON,
            "split_time": SPLIT_TIME,
            "plant": plant,
        },
        lstm_scalers_path,
    )

    print("\n========== LSTM TRAINING ==========")
    print(f"Sub-train windows: {len(X_subtrain_raw)} | Val windows: {len(X_val_raw)} | Test windows: {test_mask.sum()}")
    print(f"Best Val MSE (scaled): {best_val_loss:.4f}")
    print(f"Saved model to:   {lstm_model_path}")
    print(f"Saved scalers to: {lstm_scalers_path}")

    return model


if __name__ == "__main__":
    train_lstm(plant=plant_argument())
