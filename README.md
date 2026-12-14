# Solar Power Forecasting and Appliance Scheduling

Predict hourly solar power for the next 24 hours and find times to run a water pump, washing machine or EV charger when solar supply can cover the load.

This Streamlit app uses historical readings from **two solar plants**. Each plant has its own Random Forest, PyTorch LSTM and scaling parameters. Select a plant to see its forecast, optimize an appliance schedule and compare the models against yesterday’s power.

[Quick start](#quick-start) · [Model accuracy](#model-accuracy) · [Scheduling demo](#scheduling-demo) · [How it works](#how-it-works) · [Project files](#project-files) · [Reproduce the results](#reproduce-the-results)

## Quick start

The project was tested with **Python 3.12.10 on Windows** using CPU inference. Open PowerShell in the project root. If the project already has a working `.venv` and the six [saved model files](#saved-models), launch the app directly.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

For a fresh environment, run these commands first.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If a plant’s models are missing, [train that plant](#reproduce-the-results) before selecting it. The dashboard loads the saved models on demand.

| Dashboard tab | What to try |
|---|---|
| **24-Hour Forecast** | Change **Solar plant** and check the forecast dates, peak power and hourly curve. |
| **Appliance Scheduler** | Edit power, duration and allowed hours. Press **Optimize Schedule** to see start times and expected grid demand. |
| **Model Evaluation** | Compare forecasts for the same hours. Start with the full-day table, where each hour counts once. |

> **Why are the dates in 2020?** This is a historical simulation. “Next 24 hours” starts after the latest usable sequence of readings in the selected plant’s CSV files. There is no live sensor or weather feed.

## Model accuracy

**The best-performing model differed by plant.** On complete test days, the LSTM led at Plant 1 with **79.34%** accuracy. Random Forest led at Plant 2 with **77.04%**. These scores were reproduced with the saved models and [evaluation code](src/evaluate.py).

| Plant and test dates | Yesterday repeated | Random Forest | LSTM used by the app |
|---|---:|---:|---:|
| Plant 1 · June 12–16, 2020 · 120 hours | 77.50% | 76.78% | **79.34%** |
| Plant 2 · June 12–17, 2020 · 144 hours | 72.81% | **77.04%** | 72.52% |

### What does accuracy mean here?

Solar power is a continuous number. The app measures the total size of prediction errors relative to the total measured output using **weighted absolute percentage error (WAPE)**.

```text
WAPE (%)     = 100 × sum(|actual − predicted|) / sum(|actual|)
Accuracy (%) = max(0, 100 − WAPE)
```

For example, Plant 1’s LSTM has a WAPE of 20.66%, so its accuracy score is **100 − 20.66 = 79.34%**. This score describes the size of the errors across the test period. It does not count how many hours were predicted exactly.

### Full-day error metrics

| Plant | Model | MAE ↓ | RMSE ↓ | R² ↑ | WAPE ↓ |
|---|---|---:|---:|---:|---:|
| 1 | Persistence | 1,412.07 | 2,768.19 | 0.8780 | 22.50% |
| 1 | Random Forest | 1,457.44 | 2,594.82 | 0.8928 | 23.22% |
| 1 | LSTM | **1,297.00** | **2,223.71** | **0.9213** | **20.66%** |
| 2 | Persistence | 1,222.14 | 2,161.94 | 0.8364 | 27.19% |
| 2 | Random Forest | **1,032.17** | **1,953.45** | **0.8664** | **22.96%** |
| 2 | LSTM | 1,235.38 | 2,078.94 | 0.8487 | 27.48% |

- **Persistence** repeats the measured power from the same hour yesterday. It shows how well a simple daily rule works.
- **MAE** is the average absolute error in the plant’s power units. **RMSE** gives larger errors more weight. Lower values are better for both.
- **R²** compares squared errors with predicting the test-period mean. A perfect score is 1. An R² of 0.9213 should be reported separately from percentage accuracy.
- **LSTM** in these tables means the app’s forecast after setting negative values to zero. The dashboard also shows raw predictions and errors for hours when measured output was positive.

<details>
<summary>Why do the other evaluation tables show different scores?</summary>

The overlapping test advances the forecast start by one hour. Two consecutive forecasts share 23 target hours, so a single hour can count many times at different forecast distances.

| Plant | 24-hour forecasts | Forecast–hour pairs | Random Forest accuracy | LSTM accuracy |
|---|---:|---:|---:|---:|
| 1 | 106 | 2,544 | 77.23% | 79.19% |
| 2 | 124 | 2,976 | 76.98% | 75.89% |

The forest also has a separate chronological test using the last 20% of rows with a valid previous-day reading. It scores 76.24% on 146 Plant 1 rows and 75.43% on 157 Plant 2 rows. Use the matched tables above when comparing the forest with the LSTM.

</details>

## Scheduling demo

**Try changing only the pump’s start time.** Select Plant 1 and optimize the default appliances. Then set the water pump’s **Earliest Hour** to 19 and **Deadline Hour** to 21. Optimize again.

| Plant 1 scenario | Scheduled energy | Expected grid shortfall | Predicted solar coverage |
|---|---:|---:|---:|
| Default operating windows | 34,000 | 0 | 100.00% |
| Pump restricted to 19:00–21:00 | 34,000 | 8,000 | 76.47% |

The pump draws 4,000 units for two hours. Both evening hours have zero predicted solar output, so the grid must supply the pump’s full 8,000 units of energy in this simulation. Total appliance demand stays the same.

Google OR-Tools CP-SAT selects one uninterrupted block per appliance. Appliances may overlap. The solver accounts for combined demand, penalizes grid shortfall and favors earlier starts when shortfall is equal. A deadline of 15 means the appliance must finish by 15:00.

**Solar coverage** is the share of scheduled demand met by predicted solar power. Even 100% coverage depends on the forecast being realized. The app assumes no other loads or battery and does not control physical appliances.

## How it works

```mermaid
flowchart TD
    A[Select Plant 1 or Plant 2] --> B[Generation CSV]
    A --> C[Weather CSV]
    B --> D[Sum inverter power by timestamp]
    C --> E[Average sensor readings by timestamp]
    D --> F[Match timestamps and keep complete hours]
    E --> F
    F --> G[Random Forest]
    F --> H[Direct 24-hour LSTM]
    F --> I[Yesterday's power]
    G --> J[Compare on matching test hours]
    H --> J
    I --> J
    H --> K[24 hourly AC power predictions]
    K --> L[OR-Tools scheduler]
    M[Appliance requirements] --> L
    L --> N[Start times and expected grid demand]
```

### 1. Prepare each plant separately

The [dataset](dataset/) spans May 15 through June 17, 2020. Each plant has 22 inverter IDs and one weather sensor ID. The loader checks the site ID before combining records. This prevents two plants reporting at the same time from being counted as one.

| Input or processing step | Plant 1 | Plant 2 |
|---|---:|---:|
| Plant ID | 4135001 | 4136001 |
| Generation rows | 68,778 | 67,698 |
| Weather rows | 3,182 | 3,259 |
| Incomplete hours removed | 34 | 5 |
| Complete hours retained | 782 | 811 |
| Continuous stretches | 11 | 6 |

At each 15-minute timestamp, the code adds AC power across inverters. It then averages four quarter-hour totals to get hourly plant power. The hourly filter requires four power readings and four irradiation readings. Missing hours leave gaps.

### 2. Train and compare two approaches

| | Random Forest | Long Short-Term Memory (LSTM) |
|---|---|---|
| What it learns from | Hour sine and cosine, weekday, power exactly 24 hours earlier | Previous 24 hours of AC power, irradiation, air temperature, module temperature, hour sine and cosine, and weekday |
| How it predicts | Averages 200 trees with maximum depth 10 | Reads the sequence through two layers of 64 hidden units and returns 24 values at once |
| How it handles gaps | Looks up yesterday’s timestamp and drops rows without a match | Builds examples only within uninterrupted hourly stretches |
| Role in the app | Historical comparison | Forecast chart and scheduler input for both sites |

Training uses earlier observations and testing uses later ones. Each LSTM training example needs 24 hours of input followed by 24 hours of known answers. The code discards examples whose answers cross split boundaries. It fits scalers only on the training subset and uses validation error to select the best weights over 80 epochs. No measured future weather enters the forecast.

### 3. Forecast from the latest continuous day

| Plant | Forecast window in 2020 | Peak predicted AC power |
|---|---|---:|
| 1 | June 17, 06:00 through June 18, 05:00 | 20,048.55 at 11:00 |
| 2 | June 18, 00:00 through June 18, 23:00 | 14,075.07 at 13:00 |

Plant 1 has a gap at June 17, 06:00. Only 17 consecutive hours follow it, so the model uses the previous complete stretch ending at 05:00. Plant 2 has all 24 hours of June 17 available.

The scheduler always takes the direct LSTM forecast. Plant 2’s stronger full-day Random Forest result makes a forest-based scheduling comparison a useful future experiment.

## Project files

| File | Responsibility |
|---|---|
| [app.py](app.py) | Streamlit plant selector, charts, appliance editor and evaluation tables |
| [src/load_data.py](src/load_data.py) | Select and validate CSV pairs, parse dates and resolve model filenames |
| [src/preprocessing.py](src/preprocessing.py) | Aggregate inverters, join weather and remove incomplete hours |
| [src/train_rf.py](src/train_rf.py) | Create previous-day features and train a forest |
| [src/train_lstm.py](src/train_lstm.py) | Build continuous sequences, scale data and train the neural network |
| [src/predict.py](src/predict.py) | Load saved models and generate predictions |
| [src/evaluate.py](src/evaluate.py) | Align target hours and calculate errors and accuracy |
| [src/scheduler.py](src/scheduler.py) | Enforce operating constraints and estimate solar and grid use |
| [notebooks/data_analysis.ipynb](notebooks/data_analysis.ipynb) | Explore weather and generation, inspect errors and compare both plants in section 13 |
| [requirements.txt](requirements.txt) | Python dependencies |

### Saved models

Keep each plant’s three files together in [models/](models/). The forest is needed for the evaluation tab. The LSTM weights and matching scalers are needed to forecast in the original power units.

| Contents | Plant 1 | Plant 2 |
|---|---|---|
| Random Forest | `rf_model.joblib` | `plant_2_rf_model.joblib` |
| LSTM weights and configuration | `lstm_model.pth` | `plant_2_lstm_model.pth` |
| Input and output scalers | `lstm_scalers.joblib` | `plant_2_lstm_scalers.joblib` |

## Reproduce the results

From the project root in PowerShell, run the saved models without retraining.

```powershell
.\.venv\Scripts\python.exe src/evaluate.py --plant 1
.\.venv\Scripts\python.exe src/evaluate.py --plant 2
.\.venv\Scripts\python.exe src/predict.py --plant 2
.\.venv\Scripts\python.exe src/scheduler.py --plant 2
```

All seven scripts accept `--plant 1` or `--plant 2` and default to Plant 1. The command-line scheduler example gives the pump a 15:00 deadline. The dashboard leaves it blank.

**Optional retraining overwrites the selected plant’s model files.** To rebuild Plant 2, run the following commands. Substitute `1` to rebuild Plant 1.

```powershell
.\.venv\Scripts\python.exe src/train_rf.py --plant 2
.\.venv\Scripts\python.exe src/train_lstm.py --plant 2
.\.venv\Scripts\python.exe src/evaluate.py --plant 2
```

Clear the Streamlit cache after replacing data or models. The verified environment used scikit-learn 1.10.0, PyTorch 2.15.0 (CPU), Streamlit 1.68.0 and OR-Tools 9.15.6755. Most dependencies are unpinned, so retraining results may vary.

## Limits of the results

- The 34-day dataset cannot establish performance across seasons or at an unseen site. Each plant was trained and evaluated separately.
- Four timestamps can still include incomplete inverter reporting. The model can also predict small positive values at night.
- Enter appliance power in the same native `AC_POWER` units as the forecast. Energy totals use those units multiplied by hours. Verify the physical scale before quoting kWh or financial savings.

For a presentation walkthrough, see the [viva guide](SOLAR_PROJECT_VIVA.md). For split dates, model settings and detailed experiments, see the [project notes](AI_AGENT_PROJECT_CONTEXT.md).
