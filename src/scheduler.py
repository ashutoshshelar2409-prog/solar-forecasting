from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from ortools.sat.python import cp_model

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from predict import predict_lstm_next_24h  # noqa: E402
from load_data import plant_argument
from preprocessing import preprocess_data  # noqa: E402


@dataclass
class Appliance:
    """Appliance scheduling specification (power in same units as AC_POWER)."""

    name: str
    power: float
    duration_hours: int
    earliest_start_hour: int | None = None
    deadline_hour: int | None = None


def _valid_start_indices(
    timestamps: pd.Series,
    duration_hours: int,
    earliest_start_hour: int | None,
    deadline_hour: int | None,
) -> list[int]:
    """Return valid contiguous start indices respecting duration and optional clock constraints."""
    horizon = len(timestamps)
    if duration_hours < 1 or duration_hours > horizon:
        return []

    hours = timestamps.dt.hour.tolist()
    valid = []
    for start_idx in range(horizon - duration_hours + 1):
        block_hours = hours[start_idx : start_idx + duration_hours]
        if earliest_start_hour is not None and block_hours[0] < earliest_start_hour:
            continue
        if deadline_hour is not None:
            # Must finish by deadline_hour (e.g., deadline_hour=15 -> hours must be < 15)
            # Also handle blocks that would wrap past midnight when deadline is daytime
            if any(h >= deadline_hour for h in block_hours):
                continue
        valid.append(start_idx)
    return valid


def schedule_appliances(
    forecast_df: pd.DataFrame,
    appliances: list[Appliance],
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Schedule non-interruptible appliances over a 24-hour solar forecast using OR-Tools CP-SAT.

    Simultaneous operation is allowed; objective minimizes total grid shortfall
    (maximizing solar self-consumption).
    """
    if len(forecast_df) != 24 or not pd.to_datetime(
        forecast_df["DATE_TIME"]
    ).sort_values().diff().dropna().eq(pd.Timedelta(hours=1)).all():
        raise ValueError("Expected one plant's 24 consecutive forecast hours.")
    if not appliances:
        raise ValueError("appliances list must not be empty.")

    df = forecast_df.sort_values("DATE_TIME").reset_index(drop=True)
    timestamps = pd.to_datetime(df["DATE_TIME"])
    solar = [max(0, int(round(v))) for v in df["PREDICTED_AC_POWER"].tolist()]
    horizon = len(df)

    model = cp_model.CpModel()
    start_vars: dict[tuple[int, int], cp_model.IntVar] = {}
    valid_starts_map: dict[int, list[int]] = {}

    for a_idx, app in enumerate(appliances):
        valid_starts = _valid_start_indices(
            timestamps,
            app.duration_hours,
            app.earliest_start_hour,
            app.deadline_hour,
        )
        if not valid_starts:
            raise ValueError(
                f"No feasible contiguous {app.duration_hours}h window for '{app.name}' "
                f"(earliest={app.earliest_start_hour}, deadline={app.deadline_hour})."
            )
        valid_starts_map[a_idx] = valid_starts
        app_starts = []
        for s in valid_starts:
            var = model.new_bool_var(f"start_{a_idx}_{s}")
            start_vars[(a_idx, s)] = var
            app_starts.append(var)
        model.add(sum(app_starts) == 1)

    max_total_load = sum(max(0, int(round(app.power))) for app in appliances)
    hourly_loads = []
    shortfalls = []

    for t in range(horizon):
        load_terms = []
        for a_idx, app in enumerate(appliances):
            p_int = max(0, int(round(app.power)))
            covering_starts = [
                start_vars[(a_idx, s)]
                for s in valid_starts_map[a_idx]
                if s <= t < s + app.duration_hours
            ]
            if covering_starts:
                load_terms.append(p_int * sum(covering_starts))

        load_t = model.new_int_var(0, max_total_load, f"load_{t}")
        model.add(load_t == (sum(load_terms) if load_terms else 0))
        hourly_loads.append(load_t)

        shortfall_t = model.new_int_var(0, max_total_load, f"shortfall_{t}")
        model.add(shortfall_t >= load_t - solar[t])
        shortfalls.append(shortfall_t)

    # Primary objective: minimize grid shortfall (maximize solar self-consumption).
    # Small tie-breaker prefers earlier start indices for deterministic schedules.
    tie_breaker = sum(
        s * start_vars[(a_idx, s)]
        for a_idx in range(len(appliances))
        for s in valid_starts_map[a_idx]
    )
    model.minimize(1000 * sum(shortfalls) + tie_breaker)

    solver = cp_model.CpSolver()
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"OR-Tools solver failed with status: {solver.status_name(status)}")

    schedule_rows = []
    active_per_hour: list[list[str]] = [[] for _ in range(horizon)]

    for a_idx, app in enumerate(appliances):
        chosen_s = next(
            s for s in valid_starts_map[a_idx] if solver.value(start_vars[(a_idx, s)]) == 1
        )
        start_ts = timestamps.iloc[chosen_s]
        end_ts = timestamps.iloc[chosen_s + app.duration_hours - 1] + pd.Timedelta(hours=1)
        for t in range(chosen_s, chosen_s + app.duration_hours):
            active_per_hour[t].append(app.name)

        schedule_rows.append(
            {
                "Appliance": app.name,
                "Power": app.power,
                "Duration (h)": app.duration_hours,
                "Start Time": start_ts,
                "End Time": end_ts,
            }
        )

    hourly_rows = []
    for t in range(horizon):
        pred_solar = float(df["PREDICTED_AC_POWER"].iloc[t])
        sched_load = float(solver.value(hourly_loads[t]))
        grid_shortfall = max(0.0, sched_load - pred_solar)
        solar_used = min(pred_solar, sched_load)
        hourly_rows.append(
            {
                "DATE_TIME": timestamps.iloc[t],
                "PREDICTED_AC_POWER": round(pred_solar, 2),
                "SCHEDULED_LOAD": round(sched_load, 2),
                "SOLAR_USED": round(solar_used, 2),
                "GRID_SHORTFALL": round(grid_shortfall, 2),
                "ACTIVE_APPLIANCES": ", ".join(active_per_hour[t]) if active_per_hour[t] else "-",
            }
        )

    schedule_df = pd.DataFrame(schedule_rows)
    hourly_df = pd.DataFrame(hourly_rows)

    total_load = float(hourly_df["SCHEDULED_LOAD"].sum())
    total_solar_used = float(hourly_df["SOLAR_USED"].sum())
    total_shortfall = float(hourly_df["GRID_SHORTFALL"].sum())
    self_consumption_pct = (100.0 * total_solar_used / total_load) if total_load > 0 else 0.0

    summary = {
        "solver_status": solver.status_name(status),
        "total_scheduled_energy": round(total_load, 2),
        "solar_covered_energy": round(total_solar_used, 2),
        "grid_shortfall_energy": round(total_shortfall, 2),
        "solar_coverage_pct": round(self_consumption_pct, 2),
    }

    return schedule_df, hourly_df, summary


if __name__ == "__main__":
    plant = plant_argument()
    clean_df = preprocess_data(plant)
    forecast_df = predict_lstm_next_24h(clean_df, plant=plant)

    # Example appliances in the selected plant's native AC_POWER units
    sample_appliances = [
        Appliance(name="Water Pump", power=4000, duration_hours=2, deadline_hour=15),
        Appliance(name="EV Charger", power=7000, duration_hours=3),
        Appliance(name="Washing Machine", power=2500, duration_hours=2, earliest_start_hour=8),
    ]

    schedule_df, hourly_df, summary = schedule_appliances(forecast_df, sample_appliances)

    print("\n========== APPLIANCE SCHEDULE ==========")
    print(schedule_df.to_string(index=False))

    print("\n========== SCHEDULING SUMMARY ==========")
    for k, v in summary.items():
        print(f"{k}: {v}")

    print("\n========== HOURLY LOAD VS SOLAR ==========")
    print(hourly_df[hourly_df["SCHEDULED_LOAD"] > 0].to_string(index=False))
