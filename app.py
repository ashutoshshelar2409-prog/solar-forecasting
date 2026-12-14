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
from src.scheduler import Appliance, schedule_appliances  # noqa: E402


st.set_page_config(
    page_title="Solar Forecasting & Appliance Scheduling",
    layout="wide",
)


@st.cache_data(show_spinner="Loading and preprocessing Plant 1 dataset...")
def load_clean_data() -> pd.DataFrame:
    return preprocess_data()


@st.cache_data(show_spinner="Generating 24-hour LSTM forecast...")
def get_forecast(_clean_df: pd.DataFrame) -> pd.DataFrame:
    return predict_lstm_next_24h(_clean_df)


@st.cache_data(show_spinner="Running fair same-date model evaluation...")
def get_evaluation(_clean_df: pd.DataFrame):
    return evaluate_all(_clean_df)


def main():
    st.title("Solar Power Forecasting & Appliance Scheduling")
    st.caption(
        "Direct 24-hour PyTorch LSTM forecast + Google OR-Tools CP-SAT scheduler "
        "(Plant 1 dataset, 2020-05-15 to 2020-06-17, native AC_POWER units)."
    )

    clean_df = load_clean_data()
    forecast_df = get_forecast(clean_df)

    tab_forecast, tab_scheduler, tab_eval = st.tabs(
        ["24-Hour Forecast", "Appliance Scheduler", "Model Evaluation"]
    )

    # --------------------------------------------------
    # TAB 1: 24-HOUR FORECAST
    # --------------------------------------------------
    with tab_forecast:
        st.subheader("Next 24-Hour AC Power Forecast (Direct 24h LSTM)")
        col1, col2, col3 = st.columns(3)
        col1.metric("Peak Predicted AC_POWER", f"{forecast_df['PREDICTED_AC_POWER'].max():,.1f}")
        col2.metric("Total Predicted Energy (24h)", f"{forecast_df['PREDICTED_AC_POWER'].sum():,.1f}")
        col3.metric(
            "Forecast Window",
            f"{forecast_df['DATE_TIME'].min().strftime('%m-%d %H:%M')} -> "
            f"{forecast_df['DATE_TIME'].max().strftime('%m-%d %H:%M')}",
        )

        chart_df = forecast_df.set_index("DATE_TIME")[["PREDICTED_AC_POWER"]]
        st.line_chart(chart_df)
        st.dataframe(forecast_df, width="stretch", hide_index=True)

    # --------------------------------------------------
    # TAB 2: APPLIANCE SCHEDULER (OR-TOOLS)
    # --------------------------------------------------
    with tab_scheduler:
        st.subheader("Appliance Scheduling (OR-Tools CP-SAT)")
        st.write(
            "Configure non-interruptible appliances (power in native AC_POWER units). "
            "Leave Earliest Hour or Deadline Hour blank for no clock restriction."
        )

        default_appliances = pd.DataFrame(
            [
                {
                    "Name": "Water Pump",
                    "Power": 4000,
                    "Duration (h)": 2,
                    "Earliest Hour": None,
                    # "Deadline f": 15,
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

        if st.button("Optimize Schedule", type="primary"):
            try:
                appliances = []
                for _, row in edited_df.iterrows():
                    if pd.isna(row["Name"]) or str(row["Name"]).strip() == "":
                        continue
                    earliest = None if pd.isna(row["Earliest Hour"]) else int(row["Earliest Hour"])
                    deadline = None if pd.isna(row["Deadline Hour"]) else int(row["Deadline Hour"])
                    appliances.append(
                        Appliance(
                            name=str(row["Name"]).strip(),
                            power=float(row["Power"]),
                            duration_hours=int(row["Duration (h)"]),
                            earliest_start_hour=earliest,
                            deadline_hour=deadline,
                        )
                    )

                schedule_df, hourly_df, summary = schedule_appliances(forecast_df, appliances)

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Solver Status", summary["solver_status"])
                m2.metric("Total Scheduled Energy", f"{summary['total_scheduled_energy']:,.1f}")
                m3.metric("Solar Coverage", f"{summary['solar_coverage_pct']:.1f}%")
                m4.metric("Grid Shortfall", f"{summary['grid_shortfall_energy']:,.1f}")

                st.markdown("#### Recommended Operating Windows")
                st.dataframe(schedule_df, width="stretch", hide_index=True)

                st.markdown("#### Hourly Scheduled Load vs Predicted Solar")
                fig, ax = plt.subplots(figsize=(10, 4))
                ax.plot(
                    hourly_df["DATE_TIME"],
                    hourly_df["PREDICTED_AC_POWER"],
                    label="Predicted Solar (AC_POWER)",
                    marker="o",
                    markersize=3,
                )
                ax.bar(
                    hourly_df["DATE_TIME"],
                    hourly_df["SCHEDULED_LOAD"],
                    width=0.03,
                    alpha=0.5,
                    label="Scheduled Appliance Load",
                )
                ax.set_ylabel("AC_POWER Units")
                ax.legend()
                ax.grid(alpha=0.3)
                fig.autofmt_xdate()
                st.pyplot(fig)

                st.dataframe(hourly_df, width="stretch", hide_index=True)
            except Exception as exc:
                st.error(f"Scheduling failed: {exc}")

    # --------------------------------------------------
    # TAB 3: MODEL EVALUATION
    # --------------------------------------------------
    with tab_eval:
        st.subheader("Fair Same-Date Model Comparison")
        rf_protocol_df, fair_106_df, fair_daily_df = get_evaluation(clean_df)

        st.markdown("#### 5 Non-Overlapping Full Calendar Days (2020-06-12 to 2020-06-16)")
        st.dataframe(fair_daily_df, width="stretch", hide_index=True)

        st.markdown("#### All 106 Direct 24h Test Windows (2,544 Window-Hours)")
        st.dataframe(fair_106_df, width="stretch", hide_index=True)

        st.markdown("#### Original Random Forest 1-Step-Ahead Split (146 Rows)")
        st.dataframe(rf_protocol_df, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
