
# SOLAR ENERGY FORECASTING AND APPLIANCE SCHEDULING SYSTEM
## Master Project Context & AI Agent Configuration Document

**Document Type:** Project Specification + AI Agent Instructions  
**Project:** Solar Energy Forecasting and Appliance Scheduling System  
**Last Updated:** 14 December 2026  
**Current Phase:** Forecasting Evaluation Complete; Preparing Appliance Scheduling  
**Primary Language:** Python  
**Primary ML Frameworks:** Scikit-learn and PyTorch  

---

# 1. PURPOSE OF THIS DOCUMENT

This document is the central knowledge source for any AI coding agent working on this project.

The AI agent must read and understand this document before:
- Modifying existing code.
- Creating new code.
- Designing ML architectures.
- Training or evaluating models.
- Changing preprocessing logic.
- Adding new features.
- Configuring project tasks.
- Recommending architectural changes.

The goal is to ensure that the AI agent understands the actual project instead of inventing requirements, changing the architecture unnecessarily, or making assumptions about the dataset.

## 1.1 Strict AI Agent Rules

The following rules are mandatory.

1. Never invent project information, dataset values, model results, files, functions, or implementation status.
2. Never assume a feature exists without checking the actual codebase.
3. Always inspect existing code before modifying it.
4. Preserve the existing project structure unless the user approves a change.
5. Do not create additional files or directories without approval.
6. Do not replace existing working code unnecessarily.
7. Never use random train/test splitting for time-series forecasting.
8. Never introduce future information into model training or prediction.
9. Never use actual future weather measurements as day-ahead forecast inputs.
10. Never construct LSTM sequences across missing timestamps.
11. Never claim that a model is better without comparing measured evaluation results.
12. Never fabricate accuracy, MAE, RMSE, R², or other metrics.
13. Clearly distinguish confirmed facts, assumptions, suggestions, and unknown information.
14. Do not switch from PyTorch to TensorFlow.
15. Do not implement appliance scheduling during the current forecasting phase.
16. Do not implement authentication or user-profile functionality.
17. Do not migrate notebook experiments into Python scripts prematurely.
18. Do not claim code has been tested unless it has actually been executed.
19. Ask the user before making major architectural decisions.
20. If information is missing, explicitly state that it is unknown.

**Most important rule: The AI agent must follow the existing project decisions rather than redesigning the project independently.**

---

# 2. PROJECT OVERVIEW

## 2.1 Project Objective

The objective is to develop a machine learning-based solar energy forecasting system.

The system will predict the expected solar power generation for the next day using historical solar generation data and legitimate forecasting inputs.

In the future, these predictions will be used to recommend suitable operating times for electrical appliances.

The project consists of two major components:

### Component 1: Solar Power Forecasting

The forecasting model predicts hourly solar power generation.

Input information may include:
- Historical solar power generation.
- Time-based features.
- Historical weather information.
- Weather forecasts available before the target day.

Output:
- Predicted hourly AC power generation.

### Component 2: Appliance Scheduling

This component will use predicted solar availability to recommend when appliances should operate.

Example:

A user wants to operate a water pump.

Requirements:
- Power requirement: Appliance-specific.
- Operating duration: 2 hours.
- Deadline: Before 3 PM.

The scheduling system should recommend a suitable operating window based on expected solar availability.

The primary optimization objective is:

**Maximize solar self-consumption and reduce dependence on grid electricity.**

Important: Appliance scheduling is a future development phase. The current focus is exclusively on the forecasting model.

---

# 3. CURRENT PROJECT SCOPE

## 3.1 Current Development Scope

The current development phase includes:

1. Dataset loading.
2. Data validation.
3. Data preprocessing.
4. Exploratory Data Analysis.
5. Feature engineering.
6. Random Forest model development.
7. LSTM model development using PyTorch.
8. Model evaluation.
9. Model comparison.
10. Prediction analysis.

## 3.2 Future Development Scope

These features are planned but are not currently implemented or confirmed complete:

- Day-ahead weather forecast integration.
- Appliance scheduling.
- Solar self-consumption optimization.
- Google OR-Tools integration.
- Streamlit frontend.
- Model prediction interface.
- Application deployment.

## 3.3 Features Outside the Agreed Scope

Do not introduce the following without explicit approval:

- User authentication.
- User profile management.
- Unnecessary database systems.
- Unnecessary cloud infrastructure.
- Unrelated recommendation systems.
- Features unrelated to solar forecasting or appliance scheduling.

---

# 4. TECHNOLOGY STACK

The agreed technology stack is:

| Component | Technology |
|---|---|
| Programming language | Python |
| Data manipulation | Pandas |
| Numerical operations | NumPy |
| Data visualization | Matplotlib / Plotly |
| Machine learning | Scikit-learn |
| Deep learning | PyTorch |
| Random Forest model | RandomForestRegressor |
| Deep learning model | LSTM |
| Random Forest serialization | Joblib |
| PyTorch model serialization | .pth |
| Future optimization | Google OR-Tools |
| Future frontend | Streamlit |
| Development environment | VS Code / Jupyter Notebook |

Do not introduce another framework without discussing it with the user.

---

# 5. PROJECT DIRECTORY STRUCTURE

The agreed project structure is:

```text
solar-forecasting/
│
├── dataset/
│   ├── Plant_1_Generation_Data.csv
│   └── Plant_1_Weather_Sensor_Data.csv
│
├── models/
│
├── notebooks/
│   └── data_analysis.ipynb
│
├── src/
│   ├── load_data.py
│   ├── preprocessing.py
│   ├── train_rf.py
│   ├── train_lstm.py
│   ├── predict.py
│   └── evaluate.py
│
├── app.py
└── requirements.txt
```

## Directory Responsibilities

### dataset/

Contains the original datasets.

The original CSV files must not be overwritten during preprocessing.

### models/

Stores trained model artifacts.

Expected formats:
- Random Forest: `.joblib` (`models/rf_model.joblib`)
- LSTM: `.pth` (`models/lstm_model.pth`) + scalers (`models/lstm_scalers.joblib`)

These artifacts have been generated by `src/train_rf.py` and `src/train_lstm.py`.

### notebooks/

Contains experimentation and analysis.

Currently used:
- `data_analysis.ipynb`

All exploratory modelling and evaluation should continue here until the experiments are stable.

### src/

Contains reusable Python modules.

Responsibilities:

| File | Responsibility |
|---|---|
| load_data.py | Dataset loading and validation |
| preprocessing.py | Data cleaning and preprocessing |
| train_rf.py | Random Forest training |
| train_lstm.py | PyTorch LSTM training |
| predict.py | Model prediction |
| evaluate.py | Model evaluation |

### app.py

Future Streamlit application entry point.

Do not build the frontend during the current modelling phase unless requested.

### requirements.txt

Contains project dependencies.

---

# 6. DEVELOPMENT ENVIRONMENT

Known environment:

- Operating System: Windows.
- Shell: PowerShell.
- Python: 3.12.10.
- pip: 26.3.1.
- Virtual environment: `.venv`.
- PyTorch: CPU-only installation.
- CUDA availability: False in the last confirmed environment check.

Project location:

```text
C:\Users\ASHUTOSH\OneDrive\Pictures\Desktop\A.I\Machinelearning\project\solar-forecasting
```

Important environment rules:

- Always activate `.venv` before executing Python commands.
- Do not use the separate MSYS2 Python interpreter.
- Do not assume GPU acceleration is available.
- CPU training is acceptable for initial experiments.
- Verify the current environment before suggesting installation or dependency changes.

---

# 7. DATASET INFORMATION

The project uses the Kaggle Solar Power Generation dataset.

Two CSV files are being used.

## 7.1 Generation Dataset

Filename:

```text
Plant_1_Generation_Data.csv
```

Observed shape:

```text
(68778, 7)
```

Columns:

| Column | Description |
|---|---|
| DATE_TIME | Timestamp of the reading |
| PLANT_ID | Solar plant identifier |
| SOURCE_KEY | Inverter identifier |
| DC_POWER | Direct current power |
| AC_POWER | Alternating current power |
| DAILY_YIELD | Daily energy yield |
| TOTAL_YIELD | Total energy yield |

Known characteristics:

- 22 inverter sources.
- Measurements recorded at 15-minute intervals.
- Contains generation readings for Plant 1.
- AC_POWER is the current prediction target.

Important:

The plant has multiple inverter records at the same timestamp.

Plant-level power is calculated by aggregating the inverter readings.

## 7.2 Weather Dataset

Filename:

```text
Plant_1_Weather_Sensor_Data.csv
```

Observed shape:

```text
(3182, 6)
```

Columns:

| Column | Description |
|---|---|
| DATE_TIME | Timestamp |
| PLANT_ID | Plant identifier |
| SOURCE_KEY | Weather sensor identifier |
| AMBIENT_TEMPERATURE | Ambient temperature |
| MODULE_TEMPERATURE | Solar module temperature |
| IRRADIATION | Solar irradiation |

Known characteristics:

- One weather sensor source.
- Measurements recorded at 15-minute intervals.

## 7.3 Timestamp Formats

Generation dataset:

```python
format="%d-%m-%Y %H:%M"
```

Weather dataset:

```python
format="%Y-%m-%d %H:%M:%S"
```

The two datasets use different timestamp formats.

Never assume they use the same format.

## 7.4 Dataset Date Range

Observed date range:

```text
2020-05-15 00:00
to
2020-06-17 23:45
```

The dataset contains approximately 34 days of observations.

## 7.5 Dataset Limitations

The AI agent must understand these limitations:

1. The dataset contains only a short historical period.
2. It does not cover a complete year.
3. Seasonal generalization cannot be established.
4. The data represents one solar plant.
5. Historical weather observations are not weather forecasts.
6. Actual future irradiation cannot be known at the time of a day-ahead prediction.
7. The units of recorded power should not be assumed to be kW or MW without verification.

Do not claim the model works reliably for every solar plant or every season.

---

# 8. DATA LOADING IMPLEMENTATION

File:

```text
src/load_data.py
```

A working implementation has already been created.

Responsibilities:

1. Load generation CSV.
2. Load weather CSV.
3. Validate required columns.
4. Parse timestamps using the correct formats.
5. Display dataset dimensions.
6. Display missing-value information.
7. Display date ranges.

The implementation has run successfully.

Do not rewrite it without inspecting the existing file and identifying a real problem.

---

# 9. DATA PREPROCESSING

File:

```text
src/preprocessing.py
```

The preprocessing pipeline has been implemented and executed successfully.

## 9.1 Generation Aggregation

Generation readings are grouped by timestamp.

Operations:

- Sum AC_POWER.
- Sum DC_POWER.
- Count unique SOURCE_KEY values.

Reason:

There are multiple inverters, but the model requires plant-level generation.

## 9.2 Weather Aggregation

Weather readings are grouped by timestamp.

Operations:

- Average AMBIENT_TEMPERATURE.
- Average MODULE_TEMPERATURE.
- Average IRRADIATION.
- Count weather readings.

## 9.3 Dataset Merging

Generation and weather datasets are merged using:

```python
DATE_TIME
```

The merge uses one-to-one validation.

## 9.4 Hourly Resampling

The 15-minute observations are converted into hourly observations.

Operations:

- Average AC_POWER.
- Average DC_POWER.
- Average weather features.
- Preserve reading counts.

## 9.5 Data Cleaning

An hourly observation is retained only when:

```python
READING_COUNT == 4
```

and

```python
WEATHER_READING_COUNT == 4
```

This ensures that a complete hour contains four generation readings and four weather readings.

## 9.6 Confirmed Preprocessing Results

| Operation | Result |
|---|---:|
| Unique generation timestamps | 3158 |
| Unique weather timestamps | 3182 |
| Matched timestamps | 3157 |
| Unmatched generation timestamps | 1 |
| Hourly dataset before cleaning | 816 rows |
| Incomplete hours | 34 |
| Final cleaned dataset | 782 rows |
| Final columns | 8 |
| Missing values | 0 |
| Duplicate timestamps | 0 |

Final DataFrame columns:

```python
[
    "DATE_TIME",
    "AC_POWER",
    "DC_POWER",
    "AMBIENT_TEMPERATURE",
    "MODULE_TEMPERATURE",
    "IRRADIATION",
    "READING_COUNT",
    "WEATHER_READING_COUNT"
]
```

The final dataset has:

```text
782 rows × 8 columns
```

All retained rows have four generation readings and four weather readings.

Important:

Removing incomplete hours creates gaps in the time series.

Therefore:

**A DataFrame without missing values does not necessarily represent a continuous time series.**

---

# 10. EXPLORATORY DATA ANALYSIS

Notebook:

```text
notebooks/data_analysis.ipynb
```

The following work has been completed:

- Dataset inspection.
- Missing-value analysis.
- Duplicate timestamp analysis.
- Statistical analysis.
- AC power time-series visualization.
- Average hourly generation analysis.
- Weather versus power visualization.
- Correlation analysis.

## 10.1 Descriptive Statistics

Observed values:

| Feature | Mean | Minimum | Maximum | Standard Deviation |
|---|---:|---:|---:|---:|
| AC_POWER | 6693.635560 | 0 | 27325.898660 | 8413.046428 |
| DC_POWER | 68444.874145 | Not recorded | 280237.629462 | Not recorded |
| AMBIENT_TEMPERATURE | 25.561440 | Not recorded | 34.989174 | Not recorded |
| MODULE_TEMPERATURE | 31.166121 | Not recorded | 61.492077 | Not recorded |
| IRRADIATION | 0.229691 | Not recorded | 1.011703 | Not recorded |

Do not invent missing statistical values.

## 10.2 AC Power Pattern

Observed pattern:

- Power is approximately zero at night.
- Generation increases in the morning.
- Generation peaks around midday.
- Generation decreases in the evening.

The average hourly generation profile peaks around 11 AM.

## 10.3 Irregular Generation Changes

Irregular dips were observed around:

- 2020-05-21
- 2020-06-05
- 2020-06-10
- 2020-06-14

Their exact causes are unknown.

Do not automatically classify these events as cloud cover, equipment failure, or inverter faults.

## 10.4 Correlation Analysis

Observed correlations with AC_POWER:

| Feature | Correlation |
|---|---:|
| DC_POWER | 0.999998 |
| IRRADIATION | 0.997588 |
| MODULE_TEMPERATURE | 0.971333 |
| AMBIENT_TEMPERATURE | 0.736199 |

Interpretation:

- Irradiation has a very strong positive relationship with AC power.
- DC_POWER is extremely strongly correlated with AC_POWER.
- Temperature features also show positive correlations.

Important:

These are historical contemporaneous correlations.

They do not prove causality and do not prove that the features are available for future predictions.

---

# 11. FEATURE ENGINEERING

Feature engineering is being performed in the notebook.

Current modelling DataFrame:

```python
model_df = df[["DATE_TIME", "AC_POWER"]].copy()
```

## 11.1 Time Features

```python
model_df["HOUR"] = model_df["DATE_TIME"].dt.hour

model_df["DAY_OF_WEEK"] = (
    model_df["DATE_TIME"].dt.day_of_week
)

model_df["HOUR_SIN"] = np.sin(
    2 * np.pi * model_df["HOUR"] / 24
)

model_df["HOUR_COS"] = np.cos(
    2 * np.pi * model_df["HOUR"] / 24
)
```

Purpose:

- HOUR represents the hour of the day.
- DAY_OF_WEEK represents the day of the week.
- HOUR_SIN and HOUR_COS represent cyclical time.

Cyclical encoding prevents the model from treating 11 PM and midnight as distant values.

## 11.2 Previous-Day AC Power

A 24-hour lag feature is created.

```python
lag_data = df[["DATE_TIME", "AC_POWER"]].copy()

lag_data["DATE_TIME"] += pd.Timedelta(hours=24)

lag_data = lag_data.rename(
    columns={
        "AC_POWER": "AC_POWER_LAG_24H"
    }
)

model_df = model_df.merge(
    lag_data,
    on="DATE_TIME",
    how="left",
    validate="one_to_one"
)
```

This feature represents:

**AC power at the same hour on the previous day.**

Observed results:

| Metric | Value |
|---|---:|
| Total rows | 782 |
| Valid 24-hour lag values | 726 |
| Missing lag values | 56 |

Important:

This is a timestamp-based lag.

Never replace it with the previous available row without checking timestamps.

---

# 12. TIME-SERIES CONTINUITY

The cleaned dataset contains missing hourly timestamps.

Observed time differences:

| Difference | Count |
|---|---:|
| 1 hour | 771 |
| 2 hours | 4 |
| 3 hours | 2 |
| 4 hours | 1 |
| 6 hours | 1 |
| 10 hours | 2 |

This is particularly important for LSTM.

## Mandatory LSTM Rule

An LSTM sequence must contain observations that are exactly one hour apart.

For example:

Valid sequence:

```text
09:00
10:00
11:00
12:00
13:00
```

Invalid sequence:

```text
09:00
10:00
12:00
13:00
14:00
```

The missing 11:00 observation means the second sequence is not a continuous hourly sequence.

The AI agent must identify continuous groups before constructing LSTM windows.

Never silently bridge timestamp gaps.

---

# 13. RANDOM FOREST MODEL

The first machine learning model is Random Forest Regression.

Library:

```python
from sklearn.ensemble import RandomForestRegressor
```

## 13.1 Selected Features

```python
features = [
    "HOUR_SIN",
    "HOUR_COS",
    "DAY_OF_WEEK",
    "AC_POWER_LAG_24H"
]
```

Target:

```python
target = "AC_POWER"
```

Dataset preparation:

```python
rf_df = model_df.dropna(
    subset=["AC_POWER_LAG_24H"]
).copy()

X = rf_df[features]

y = rf_df[target]
```

Observed shapes:

```text
X: (726, 4)
y: (726,)
```

## 13.2 Train/Test Split

Chronological split:

```python
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    shuffle=False
)
```

Observed:

| Dataset | Shape |
|---|---|
| Training | (580, 4) |
| Testing | (146, 4) |

Training period:

```text
2020-05-16 02:00
to
2020-06-11 20:00
```

Testing period:

```text
2020-06-11 21:00
to
2020-06-17 23:00
```

Important:

The data was filtered for valid lag values before splitting.

The retained records still contain timestamp gaps.

Future experiments should explicitly verify the evaluation protocol.

## 13.3 Model Configuration

```python
rf_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)

y_pred = rf_model.predict(X_test)
```

## 13.4 Measured Results

| Metric | Result |
|---|---:|
| MAE | 1436.90 |
| RMSE | 2630.72 |
| R² | 0.8868 |

These are experimental test results, not guaranteed production performance.

## 13.5 Prediction Observations

The model:

- Follows the overall daily generation pattern.
- Predicts night-time near-zero power.
- Captures morning generation increases.
- Captures approximate peak timing.
- Smooths sudden intraday drops.
- Underestimates some large generation peaks.
- Sometimes overestimates during sudden generation decreases.

---

# 14. BASELINE COMPARISON

A forecasting model must be compared against a simple baseline.

## 14.1 Persistence Baseline

Prediction:

```python
baseline_pred = X_test[
    "AC_POWER_LAG_24H"
].values
```

This assumes that today's power at a given hour will be equal to yesterday's power at the same hour.

Measured results:

| Metric | Persistence Baseline |
|---|---:|
| MAE | 1421.18 |
| RMSE | 2839.20 |

Comparison:

- Persistence has slightly better overall MAE.
- Random Forest has better overall RMSE.
- Random Forest is not clearly superior across all metrics.

## 14.2 Daytime Evaluation

Daytime mask:

```python
daytime_mask = y_test > 0
```

Number of daytime observations:

```text
77
```

Measured results:

| Model | MAE | RMSE |
|---|---:|---:|
| Persistence | 2694.7036 | 3909.5568 |
| Random Forest | 2724.4857 | 3622.4826 |

Interpretation:

- Persistence has slightly better MAE.
- Random Forest has better RMSE.

## 14.3 Lag-Only Random Forest

A separate model was trained using only:

```python
["AC_POWER_LAG_24H"]
```

Configuration:

```python
lag_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=10,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)
```

Results:

| Metric | Result |
|---|---:|
| MAE | 1615.87 |
| RMSE | 2974.14 |

Interpretation:

The full-feature Random Forest performs better than the lag-only Random Forest.

However, the persistence baseline still has better overall MAE than the full-feature Random Forest.

---

# 15. RANDOM FOREST FEATURE IMPORTANCE

Observed feature importance:

| Feature | Importance |
|---|---:|
| HOUR_COS | 0.878207 |
| AC_POWER_LAG_24H | 0.102862 |
| DAY_OF_WEEK | 0.011470 |
| HOUR_SIN | 0.007461 |

Interpretation:

- HOUR_COS has the largest individual importance.
- The two cyclical time features should be considered together.
- Feature importance does not prove causality.
- These values apply to the trained experiment and must not be assumed to apply to future models.

---

# 16. RANDOM FOREST ERROR ANALYSIS

Some of the largest errors were:

| Timestamp | Actual | RF Prediction | Persistence | RF Absolute Error |
|---|---:|---:|---:|---:|
| 2020-06-17 15:00 | 4637.75 | 15663.54 | 10940.11 | 11025.79 |
| 2020-06-14 12:00 | 14370.60 | 24653.53 | 25740.47 | 10282.92 |
| 2020-06-16 12:00 | 12566.98 | 19963.05 | 15093.74 | 7396.07 |
| 2020-06-13 14:00 | 22933.94 | 15827.48 | 15329.36 | 7106.45 |
| 2020-06-15 13:00 | 12361.33 | 19139.14 | 20411.99 | 6777.81 |

Observations:

- Some actual values were significantly lower than the previous day's generation.
- Some actual values were higher than the previous day's generation.
- Historical time features and previous-day generation cannot fully predict unexpected changes.
- Irradiation is strongly positively related to actual generation in the historical observations.

Important:

Actual test-period irradiation was used for retrospective diagnosis only.

It must not be used as a future day-ahead input.

---

# 17. LSTM MODEL DEVELOPMENT

Framework:

```python
PyTorch
```

The LSTM model has been implemented and evaluated in `notebooks/data_analysis.ipynb` and modularized in `src/train_lstm.py`.

## 17.1 Confirmed Continuous Hourly Group Analysis

Executed on the cleaned Plant 1 dataset (`782` hourly rows):

- **Number of continuous groups:** `11`
- **Distribution:** `min = 5`, `25% = 20.0`, `median = 31.0`, `mean = 71.09`, `75% = 84.5`, `max = 327`
- **Group lengths (descending):** `327, 127, 88, 81, 45, 31, 24, 23, 17, 14, 5` hours

With `WINDOW_SIZE = 24` and `HORIZON = 24` (48 consecutive hours), 4 groups qualify (`327, 127, 88, 81`), yielding **435** valid windows without crossing any timestamp gaps.

## 17.2 LSTM Requirements

Before training:

1. Sort data by timestamp.
2. Identify continuous hourly groups.
3. Build sliding windows inside each group.
4. Never cross a missing timestamp.
5. Choose an input sequence length.
6. Define the prediction horizon.
7. Split chronologically.
8. Fit scaling transformations using training data only.
9. Apply the same transformations to validation and test data.
10. Inverse-transform predictions before computing metrics if the target was scaled.
11. Compare results with the persistence baseline.
12. Report actual evaluation results.

## 17.3 Confirmed Forecasting Formulation & Architecture

Confirmed user decision: **Approach B: Direct 24-hour forecasting** (`WINDOW_SIZE = 24`, `HORIZON = 24`).

- **Input features (strictly historical at or before issue time `t`):** `AC_POWER`, `IRRADIATION`, `AMBIENT_TEMPERATURE`, `MODULE_TEMPERATURE`, `HOUR_SIN`, `HOUR_COS`, `DAY_OF_WEEK`.
- **Chronological leakage-safe split (`SPLIT_TIME = 2020-06-11 21:00:00`):**
  - Sub-train: `237` windows (`2020-05-17 02:00` to `2020-06-08 23:00`)
  - Validation: `46` windows (`2020-06-09 00:00` to `2020-06-11 20:00`)
  - Test: `106` windows (`target_start >= 2020-06-11 21:00`, covering through `2020-06-17 23:00`)
  - Excluded straddling windows: `23` (train/test boundary)
- **Scaling:** `StandardScaler` fit on sub-training data only; predictions are inverse-transformed (and clipped `>= 0` for physical non-negativity) before evaluation.
- **Model (`SolarLSTM`):** 2-layer PyTorch LSTM (`hidden_size=64`, `dropout=0.2`) + Linear/ReLU head (`64 -> 24`), trained on CPU for 80 epochs with Adam (`lr=1e-3`, `weight_decay=1e-4`), best validation MSE `0.0910` (scaled).

## 17.4 Fair Same-Date Model Comparison (`src/evaluate.py`)

### Comparison A: All 106 Test Windows (`2,544` window-hours, `target_start >= 2020-06-11 21:00`)

| Model | Overall MAE | Overall RMSE | Overall R² | Daytime MAE | Daytime RMSE |
|---|---:|---:|---:|---:|---:|
| Persistence (24h) | 1495.39 | 2899.62 | 0.8705 | 2760.72 | 3939.80 |
| Random Forest (aligned 24h) | 1459.10 | 2617.23 | 0.8945 | 2693.69 | 3556.11 |
| LSTM Direct 24h (raw) | 1449.10 | 2286.98 | 0.9194 | 2345.97 | 3077.36 |
| LSTM Direct 24h (clipped >= 0) | 1333.33 | 2271.73 | 0.9205 | 2345.97 | 3077.36 |

### Comparison B: 5 Non-Overlapping Full Calendar Days (`2020-06-12` to `2020-06-16`, `120` hours)

| Model | Overall MAE | Overall RMSE | Overall R² | Daytime MAE | Daytime RMSE |
|---|---:|---:|---:|---:|---:|
| Persistence (5 full days) | 1412.07 | 2768.19 | 0.8780 | 2606.89 | 3761.22 |
| Random Forest (5 full days) | 1457.44 | 2594.82 | 0.8928 | 2690.63 | 3525.67 |
| LSTM Direct 24h raw (5 full days) | 1403.60 | 2236.74 | 0.9204 | 2210.63 | 3001.37 |
| LSTM Direct 24h clipped (5 full days) | 1297.00 | 2223.71 | 0.9213 | 2210.63 | 3001.37 |

Across both fair same-date comparisons, Direct 24-hour LSTM outperforms both Random Forest and Persistence on every measured metric.

---

# 18. CRITICAL: DAY-AHEAD FORECASTING AND DATA LEAKAGE

This section is extremely important.

A model can achieve excellent evaluation results while using information that would not actually be available when the prediction is made.

The AI agent must check every feature against the prediction time.

## 18.1 Potentially Valid Future Prediction Inputs

Depending on the forecast issue time:

- Hour of day.
- Day of week.
- Historical AC power.
- Previous-day same-hour AC power.
- Historical observations available before the forecast issue time.
- Weather forecasts for the target hours.

## 18.2 Invalid Future Information

Do not use actual target-day observations as day-ahead inputs:

- Actual target-day AC_POWER.
- Actual target-day DC_POWER.
- Actual target-day IRRADIATION.
- Actual target-day AMBIENT_TEMPERATURE.
- Actual target-day MODULE_TEMPERATURE.

These are observed values, not future information.

## 18.3 Weather Forecast Integration

The dataset contains historical observed weather.

A genuine day-ahead prediction that uses weather information requires forecast weather data.

For example:

```text
Historical observations
        |
        v
Weather forecast provider
        |
        v
Forecast irradiation and temperature
        |
        v
Solar generation model
        |
        v
Next-day hourly power prediction
```

The weather forecast provider has not yet been selected.

Do not invent an API, provider, or integration.

## 18.4 Mandatory Feature Validation

Before adding any feature, the AI agent must answer:

1. What does the feature represent?
2. When does its value become available?
3. Is it available before the prediction is made?
4. Could it leak information from the target period?
5. Is it appropriate for day-ahead forecasting?

If the feature is unavailable at prediction time, do not use it as a future input.

---

# 19. MODEL EVALUATION REQUIREMENTS

All models must be evaluated using appropriate time-series methodology.

Metrics:

### MAE

Mean Absolute Error.

Measures average absolute prediction error.

### RMSE

Root Mean Squared Error.

Penalizes larger errors more heavily.

### R²

Coefficient of Determination.

Measures explained variance relative to a mean-target baseline.

## Evaluation Rules

- Use chronological splits.
- Do not shuffle time-series observations.
- Record train and test date ranges.
- Compare with persistence baseline.
- Report MAE and RMSE.
- Report R² where appropriate.
- Inspect actual versus predicted plots.
- Perform error analysis.
- Evaluate daytime performance where useful.
- Use the same test period when comparing models.
- Clearly label experiments using different evaluation protocols.
- Do not select a model based on one metric alone.
- Disclose the short dataset limitation.

The final model should be selected using measured results, not assumptions about which algorithm is more advanced.

---

# 20. FUTURE APPLIANCE SCHEDULING

This is a future development phase.

Do not implement it before the forecasting stage is evaluated and approved.

## 20.1 Intended User Inputs

Potential inputs:

- Appliance name.
- Appliance power requirement.
- Required operating duration.
- Deadline.

Example:

```text
Appliance: Water Pump
Required Duration: 2 hours
Deadline: 3 PM
```

## 20.2 Scheduling Objective

The main objective:

**Maximize solar self-consumption.**

The system should recommend a feasible operating window based on predicted solar availability.

## 20.3 Planned Technology

Google OR-Tools.

## 20.4 Important Unknowns

The following details have not yet been finalized:

- Whether appliances can be interrupted.
- Whether multiple appliances can run simultaneously.
- Whether household load is known.
- Whether battery storage exists.
- Exact units of appliance power.
- Whether hourly or smaller scheduling intervals are required.
- How to handle insufficient predicted solar generation.
- Appliance priority rules.

Do not invent these details.

## 20.5 Important Physical Constraint

Solar generation is not automatically equal to surplus solar power.

A realistic self-consumption scheduler may need:

- Solar generation.
- Household electricity demand.
- Grid import/export information.
- Battery information, if applicable.

Do not assume that all generated solar energy is available for a new appliance.

---

# 21. CURRENT PROJECT STATUS

| Component | Status |
|---|---|
| Dataset loading | Complete |
| Timestamp parsing | Complete |
| Generation aggregation | Complete |
| Weather aggregation | Complete |
| Dataset merging | Complete |
| Hourly resampling | Complete |
| Data cleaning | Complete |
| EDA | Complete |
| Feature engineering | Experimental |
| Random Forest | Initial experiment complete |
| Persistence baseline | Evaluated |
| Lag-only Random Forest | Evaluated |
| RF error analysis | Initial analysis complete |
| LSTM | Complete (Direct 24h, evaluated & saved) |
| Fair same-date comparison | Complete (`src/evaluate.py`) |
| Modular `src/` pipeline (`train_rf.py`, `train_lstm.py`, `evaluate.py`, `predict.py`) | Complete |
| Weather forecast integration | Not implemented |
| Appliance scheduling | Ready to begin (pending Section 20.4 constraints) |
| OR-Tools | Planned (not yet installed in `.venv`) |
| Streamlit | Planned |
| Deployment | Not specified |

---

# 22. IMMEDIATE NEXT DEVELOPMENT TASK

Core forecasting (Random Forest, Direct 24-hour PyTorch LSTM, and fair same-date evaluation) is complete.

The next task is **Component 2: Appliance Scheduling using Google OR-Tools** (Section 20):

1. Confirm the scheduling constraints in Section 20.4 (interruptibility, simultaneous operation, power units, shortfall handling).
2. Install `ortools` in `.venv` and add it to `requirements.txt`.
3. Implement the OR-Tools scheduler consuming the 24-hour `PREDICTED_AC_POWER` forecast from `src/predict.py`.
4. Verify scheduling behavior on sample appliances and forecasted days.

---

# 23. AI AGENT WORKFLOW

Whenever the AI agent receives a task, it must follow this workflow.

## Step 1: Understand

Read this document and identify the relevant section.

## Step 2: Inspect

Inspect the actual project files and notebook state.

Do not assume the documented implementation is unchanged.

## Step 3: Verify

Check:
- Existing code.
- Existing dependencies.
- Current data shape.
- Current model results.
- Existing folder structure.

## Step 4: Plan

Explain:
- What needs to change.
- Why it needs to change.
- Which files will be affected.
- What the expected output should be.

## Step 5: Implement

Make only the requested changes.

Do not add unrelated functionality.

## Step 6: Validate

Run or ask the user to run the relevant code.

Check the output.

## Step 7: Report

Summarize:
- What was changed.
- What was tested.
- What worked.
- What failed.
- What remains incomplete.

Never claim successful execution without evidence.

---

# 24. PROJECT DECISION MANAGEMENT

If the user proposes a change:

1. Compare it with the current project requirements.
2. Identify whether it changes the model, data pipeline, architecture, or scope.
3. Explain the impact.
4. Ask for approval if it changes an agreed decision.
5. Update this document only when the user confirms the new decision.

If the actual repository contradicts this document:

- Report the discrepancy.
- Do not silently overwrite the repository.
- Ask the user which version is current.

If the document does not contain enough information:

- State what is unknown.
- Ask only the necessary clarification.
- Do not fill the gap with invented assumptions.

---

# 25. FINAL INSTRUCTIONS

The AI agent is responsible for helping implement the documented project accurately.

The main objective is not to generate large amounts of code.

The main objective is to develop a reliable, properly evaluated solar power forecasting model that can later support appliance scheduling.

The agent must prioritize:

1. Correctness.
2. Data integrity.
3. Leakage prevention.
4. Time-series validity.
5. Reproducible experiments.
6. Honest evaluation.
7. Maintainable code.
8. Incremental development.
9. Respect for user-approved decisions.

**Never prioritize impressive-looking results over scientifically valid results.**

**Never hallucinate missing project information.**

**When uncertain, inspect the code, verify the data, or ask the user.**
