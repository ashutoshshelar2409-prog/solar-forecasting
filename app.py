from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from src.evaluate import evaluate_all  # noqa: E402
from src.predict import predict_lstm_next_24h  # noqa: E402
from src.preprocessing import preprocess_data  # noqa: E402
from src.scheduler import (  # noqa: E402
    Appliance,
    load_hourly_demand_profile,
    schedule_appliances,
)


st.set_page_config(
    page_title="Solar Energy & Appliance Scheduler",
    layout="wide",
)


@st.cache_data(show_spinner="Loading Plant 1 solar data...")
def load_clean_data() -> pd.DataFrame:
    return preprocess_data()


@st.cache_data(show_spinner="Generating 24-hour solar forecast...")
def get_forecast(_clean_df: pd.DataFrame) -> pd.DataFrame:
    return predict_lstm_next_24h(_clean_df)


@st.cache_data(show_spinner="Loading baseline household demand profile...")
def get_demand_profile(timestamps: pd.Series, scale: float) -> pd.Series:
    return load_hourly_demand_profile(timestamps, scale=scale)


@st.cache_data(show_spinner="Running model diagnostics...")
def get_evaluation(_clean_df: pd.DataFrame):
    return evaluate_all(_clean_df)


def _compute_daylight_summary(forecast_df: pd.DataFrame) -> tuple[str, str, float]:
    """Return peak solar hour label, usable daylight window label, and peak value."""
    peak_idx = int(forecast_df["PREDICTED_AC_POWER"].idxmax())
    peak_ts = pd.to_datetime(forecast_df.loc[peak_idx, "DATE_TIME"])
    peak_val = float(forecast_df.loc[peak_idx, "PREDICTED_AC_POWER"])
    peak_label = f"{peak_ts.strftime('%H:%M')} ({peak_val:,.0f})"

    usable = forecast_df[forecast_df["PREDICTED_AC_POWER"] >= 1000.0]
    if usable.empty:
        daylight_label = "Low solar day"
    else:
        start_h = pd.to_datetime(usable["DATE_TIME"].iloc[0]).strftime("%H:%M")
        end_h = (pd.to_datetime(usable["DATE_TIME"].iloc[-1]) + pd.Timedelta(hours=1)).strftime("%H:%M")
        daylight_label = f"{start_h} – {end_h}"
    return peak_label, daylight_label, peak_val


def main():
    st.title("Solar Availability & Appliance Scheduler")
    st.caption(
        "Plan your appliances around predicted solar surplus. "
        "Forecast reliability: ~79% typical daily energy accuracy (Direct 24h LSTM, Plant 1)."
    )

    clean_df = load_clean_data()
    forecast_df = get_forecast(clean_df)

    # Sidebar: Household demand adjustment
    with st.sidebar:
        st.header("Demand Settings")
        use_base_demand = st.checkbox(
            "Subtract baseline household demand (dataset/train.csv)",
            value=True,
            help="Schedules appliances using net surplus solar rather than gross generation.",
        )
        demand_scale = st.slider(
            "Household demand scale",
            min_value=0.5,
            max_value=5.0,
            value=1.0,
            step=0.5,
            disabled=not use_base_demand,
        )

    base_demand = (
        get_demand_profile(forecast_df["DATE_TIME"], demand_scale)
        if use_base_demand
        else pd.Series([0.0] * len(forecast_df), index=forecast_df.index)
    )
    net_surplus_total = float(
        (forecast_df["PREDICTED_AC_POWER"] - base_demand).clip(lower=0.0).sum()
    )
    peak_label, daylight_label, _ = _compute_daylight_summary(forecast_df)

    # Appliance configuration on the main page
    st.subheader("1. Your Appliances")
    default_appliances = pd.DataFrame(
        [
            {
                "Name": "Water Pump",
                "Power": 4000,
                "Duration (h)": 2,
                "Earliest Hour": None,
                "Deadline Hour": 15,
            },
            {
                "Name": "EV Charger",
                "Power": 7000,
                "Duration (h)": 3,
                "Earliest Hour": None,
                "Deadline Hour": None,
            },
            {
                "Name": "Washing Machine",
                "Power": 2500,
                "Duration (h)": 2,
                "Earliest Hour": 8,
                "Deadline Hour": None,
            },
        ]
    )

    edited_df = st.data_editor(
        default_appliances,
        num_rows="dynamic",
        width="stretch",
        column_config={
            "Name": st.column_config.TextColumn(required=True),
            "Power": st.column_config.NumberColumn(min_value=1, step=100, required=True),
            "Duration (h)": st.column_config.NumberColumn(min_value=1, max_value=24, step=1, required=True),
            "Earliest Hour": st.column_config.NumberColumn(min_value=0, max_value=23, step=1),
            "Deadline Hour": st.column_config.NumberColumn(min_value=1, max_value=24, step=1),
        },
    )

    try:
        appliances = []
        for _, row in edited_df.iterrows():
            if pd.isna(row["Name"]) or str(row["Name"]).strip() == "":
                continue
            appliances.append(
                Appliance(
                    name=str(row["Name"]).strip(),
                    power=float(row["Power"]),
                    duration_hours=int(row["Duration (h)"]),
                    earliest_start_hour=None if pd.isna(row["Earliest Hour"]) else int(row["Earliest Hour"]),
                    deadline_hour=None if pd.isna(row["Deadline Hour"]) else int(row["Deadline Hour"]),
                )
            )

        schedule_df, hourly_df, summary = schedule_appliances(
            forecast_df, appliances, base_demand=base_demand
        )

        # Top KPI Cards (actionable energy metrics — no R² or mean values)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Peak Solar Hour", peak_label)
        k2.metric("Best Daylight Window", daylight_label)
        k3.metric("24h Net Solar Surplus", f"{net_surplus_total:,.0f}")
        k4.metric(
            "Solar Coverage",
            f"{summary['solar_coverage_pct']:.1f}%",
            delta=f"Grid needed: {summary['grid_shortfall_energy']:,.0f}"
            if summary["grid_shortfall_energy"] > 0
            else "Zero grid shortfall",
            delta_color="inverse" if summary["grid_shortfall_energy"] > 0 else "normal",
        )

        # Plain-English Schedule Recommendations
        st.subheader("2. Recommended Operating Times")
        for _, row in schedule_df.iterrows():
            start_str = pd.to_datetime(row["Start Time"]).strftime("%H:%M")
            end_str = pd.to_datetime(row["End Time"]).strftime("%H:%M")
            st.success(
                f"**{row['Appliance']}** ({row['Duration (h)']}h @ {row['Power']:,.0f}): "
                f"Run from **{start_str} to {end_str}** — **{row['Solar Covered (%)']:.0f}%** solar covered"
            )

        # Combined 24-Hour Solar + Appliance Chart
        st.subheader("3. 24-Hour Solar Surplus vs. Scheduled Appliances")
        fig, ax = plt.subplots(figsize=(11, 4.2))
        ax.plot(
            hourly_df["DATE_TIME"],
            hourly_df["PREDICTED_AC_POWER"],
            label="Predicted Solar (Gross)",
            marker="o",
            markersize=3,
        )
        if use_base_demand:
            ax.plot(
                hourly_df["DATE_TIME"],
                hourly_df["NET_SOLAR_SURPLUS"],
                label="Net Solar Surplus (After Household Demand)",
                linestyle="--",
            )
        ax.bar(
            hourly_df["DATE_TIME"],
            hourly_df["SCHEDULED_LOAD"],
            width=0.03,
            alpha=0.5,
            label="Scheduled Appliance Load",
        )
        ax.set_ylabel("Power (AC_POWER units)")
        ax.legend()
        ax.grid(alpha=0.3)
        fig.autofmt_xdate()
        st.pyplot(fig)

        with st.expander("Hourly Breakdown Table", expanded=False):
            st.dataframe(hourly_df, width="stretch", hide_index=True)

    except Exception as exc:
        st.error(f"Could not generate schedule: {exc}")

    # Technical evaluation tucked away from the main user view
    with st.expander("Model Diagnostics & Evaluation (Technical)", expanded=False):
        rf_protocol_df, fair_106_df, fair_daily_df = get_evaluation(clean_df)
        st.markdown("**5 Non-Overlapping Full Calendar Days (2020-06-12 to 2020-06-16)**")
        st.dataframe(fair_daily_df, width="stretch", hide_index=True)
        st.markdown("**All 106 Direct 24h Test Windows (2,544 Window-Hours)**")
        st.dataframe(fair_106_df, width="stretch", hide_index=True)
        st.markdown("**Original Random Forest 1-Step-Ahead Split (146 Rows)**")
        st.dataframe(rf_protocol_df, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
