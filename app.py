from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from src.load_data import PLANT_IDS  # noqa: E402
from src.evaluate import evaluate_all  # noqa: E402
from src.predict import predict_lstm_next_24h  # noqa: E402
from src.preprocessing import preprocess_data  # noqa: E402
from src.scheduler import Appliance, schedule_appliances  # noqa: E402


st.set_page_config(
    page_title="Solar Forecasting & Appliance Scheduling",
    layout="wide",
)


@st.cache_data(show_spinner="Preparing hourly readings...")
def load_clean_data(plant: int) -> pd.DataFrame:
    return preprocess_data(plant)


@st.cache_data(show_spinner="Generating 24-hour LSTM forecast...")
def get_forecast(plant: int, clean_df: pd.DataFrame) -> pd.DataFrame:
    return predict_lstm_next_24h(clean_df, plant=plant)


@st.cache_data(show_spinner="Comparing models on matching dates...")
def get_evaluation(plant: int, clean_df: pd.DataFrame):
    return evaluate_all(clean_df, plant=plant)


def main():
    st.title("Solar Power Forecasting & Appliance Scheduling")
    plant = st.selectbox("Solar plant", list(PLANT_IDS), format_func=lambda n: f"Plant {n}", key="plant")
    clean_df = load_clean_data(plant)
    forecast_df = get_forecast(plant, clean_df)
    st.caption(
        f"Plant {plant} (ID {PLANT_IDS[plant]}) | {len(clean_df)} complete hours | "
        f"{clean_df.DATE_TIME.min():%Y-%m-%d} to {clean_df.DATE_TIME.max():%Y-%m-%d}. "
        "Historical simulation in native AC_POWER units. Each plant has its own models."
    )
    origin = forecast_df.DATE_TIME.min() - pd.Timedelta(hours=1)
    if origin < clean_df.DATE_TIME.max():
        st.info(f"A gap limits the last continuous 24-hour input to readings ending {origin:%Y-%m-%d %H:%M}.")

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
        st.line_chart(chart_df, alt=f"Plant {plant} hourly solar output forecast for the next 24 hours")
        st.dataframe(forecast_df, alt="Predicted AC power for each forecast hour", width="stretch", hide_index=True)

    # --------------------------------------------------
    # TAB 2: APPLIANCE SCHEDULER (OR-TOOLS)
    # --------------------------------------------------
    with tab_scheduler:
        st.subheader("Appliance Scheduling (OR-Tools CP-SAT)")
        st.write(
            f"Enter uninterrupted loads in Plant {plant} AC_POWER units. The example assumes no other loads or battery. "
            "Leave Earliest Hour or Deadline Hour blank for no clock restriction."
        )

        default_appliances = pd.DataFrame(
            [
                {
                    "Name": "Water Pump",
                    "Power": 4000,
                    "Duration (h)": 2,
                    "Earliest Hour": None,
                    "Deadline Hour": None,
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
            key=f"appliances_{plant}",
            alt="Edit appliance power, duration and permitted hours",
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

        if st.button("Optimize Schedule", type="primary", key="optimize"):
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
                m3.metric("Predicted Solar Coverage", f"{summary['solar_coverage_pct']:.1f}%")
                m4.metric("Grid Shortfall", f"{summary['grid_shortfall_energy']:,.1f}")

                st.markdown("#### Recommended Operating Windows")
                st.dataframe(schedule_df, alt="Recommended start and finish times by appliance", width="stretch", hide_index=True)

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
                st.pyplot(fig, alt="Scheduled demand compared with predicted solar supply by hour")
                plt.close(fig)

                st.dataframe(hourly_df, alt="Hourly solar use, active appliances and grid shortfall", width="stretch", hide_index=True)
            except Exception as exc:
                st.error(f"Scheduling failed: {exc}")

    # --------------------------------------------------
    # TAB 3: MODEL EVALUATION
    # --------------------------------------------------
    with tab_eval:
        st.subheader(f"Plant {plant} model evaluation")
        rf, windows, daily = get_evaluation(plant, clean_df)
        st.caption("Compare models within each table. Daytime includes hours with positive measured output.")
        for result in (daily, windows, rf):
            title = result.attrs["title"]
            st.markdown(f"#### {title}")
            st.dataframe(result, alt=f"Forecast errors for {title}", width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
