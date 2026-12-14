# Solar forecasting and appliance scheduling for two plants

## One-minute introduction

> Ma’am, my project predicts hourly solar power for the next 24 hours and recommends when to run appliances. We have generation and weather measurements from two plants. Each plant has its own Random Forest, LSTM and scaling parameters. When I change the plant in the dashboard, the input data, models, test results and scheduling forecast change together.
>
> I compare both models with a simple rule that repeats yesterday’s power. On complete test days, the LSTM performed best for Plant 1 and the Random Forest performed best for Plant 2. The scheduler uses the selected plant’s direct 24-hour LSTM prediction. It recommends operating hours that reduce expected grid demand. This demonstration uses historical observations.

## How to demonstrate it

Run this in PowerShell from the project directory.

```powershell
. .venv/Scripts/Activate.ps1
python -m streamlit run app.py
```

1. Open **24-Hour Forecast**. Select Plant 1, then Plant 2. Point out the changed forecast dates and peak values below.
2. Open **Appliance Scheduler** and press **Optimize Schedule**. Check how the load bars fit under predicted supply. Recalculate after changing plants.
3. Open **Model Evaluation**. Compare methods within the first table. Explain the additional test day at Plant 2.
4. Open section 13 of [the notebook](notebooks/data_analysis.ipynb) for the hourly profiles and actual versus predicted graphs.

| Demonstration | Plant 1 | Plant 2 |
|---|---:|---:|
| Site ID | 4135001 | 4136001 |
| Complete hourly rows | 782 | 811 |
| Forecast starts in 2020 | June 17, 06:00 | June 18, 00:00 |
| Forecast ends | June 18, 05:00 | June 18, 23:00 |
| Peak forecast | 20,048.55 at 11:00 | 14,075.07 at 13:00 |
| Complete test days | June 12–16 | June 12–17 |

Plant 1 has a gap at June 17, 06:00. Only 17 consecutive hours follow it. The predictor uses the last qualifying stretch ending at 05:00. Plant 2 has a complete June 17. The forecasts have different starting times because the required 24-hour input must stay continuous.

## What each file contributes

### Four input files

| File | Rows | Purpose |
|---|---:|---|
| [Plant 1 generation](dataset/Plant_1_Generation_Data.csv) | 68,778 | Power from 22 inverters |
| [Plant 1 weather](dataset/Plant_1_Weather_Sensor_Data.csv) | 3,182 | One weather sensor |
| [Plant 2 generation](dataset/Plant_2_Generation_Data.csv) | 67,698 | Power from its own 22 inverters |
| [Plant 2 weather](dataset/Plant_2_Weather_Sensor_Data.csv) | 3,259 | Its own weather sensor |

`DATE_TIME` identifies a measurement time, `PLANT_ID` identifies the site and `SOURCE_KEY` identifies an inverter or sensor. Panels produce DC power. Inverters convert it to AC power, the quantity we forecast. Daily and total yield are cumulative energy counters. The models do not use those counters. Weather readings describe sunlight, air temperature and module temperature.

### Seven Python modules

1. [load_data.py](src/load_data.py) selects a pair of files, checks the plant ID and required columns, and parses timestamps. Plant 1 generation uses day-month-year. The other three files use year-month-day and seconds. This module also selects the saved filenames. Omitting `--plant` selects Plant 1.
2. [preprocessing.py](src/preprocessing.py) adds inverter power at each timestamp, averages sensor values, joins by time within one plant and averages four quarter-hour readings per hour. It drops 34 hours for Plant 1 and five for Plant 2 out of 816 possible hours each. The result carries a plant label that the model functions check.
3. [train_rf.py](src/train_rf.py) trains 200 decision trees and averages their predictions. The four inputs are hour sine, hour cosine, weekday and AC power exactly 24 hours earlier. Sine and cosine place 23:00 near midnight. Joining by timestamp prevents a missing row from shifting yesterday’s value. The first 80% of eligible rows train the forest. The rest test it.
4. [train_lstm.py](src/train_lstm.py) trains a Long Short-Term Memory network. Learned gates decide which information to remember as each hour is read. Each input has 24 hours and seven features comprising historical AC power, irradiation, air temperature, module temperature, hour sine, hour cosine and weekday. Two 64-unit LSTM layers feed a network that predicts all 24 outputs at once. The model needs 48 consecutive hours per training example, including 24 known answers.
5. [predict.py](src/predict.py) restores saved learning. The LSTM scales the latest eligible input, predicts, reverses scaling and changes negative outputs to zero. Small positive predictions at night can remain. The forest helper produces predictions for historical rows with valid lags.
6. [evaluate.py](src/evaluate.py) matches model predictions by target timestamp and compares them with persistence, which repeats yesterday’s power. It reports the forest holdout separately. Full calendar days count each hour once. Overlapping windows count repeated forecasts of the same hour at different lead times.
7. [scheduler.py](src/scheduler.py) uses Google OR-Tools CP-SAT to choose one continuous block per appliance within 24 hours. Appliances can overlap. Earliest start and finish deadline limit the available choices. The solver favors lower grid shortfall and then earlier starts. It rounds power to integers for optimization.

**Example from Plant 1.** On June 16 the plant totals at 11:00, 11:15, 11:30 and 11:45 were 24,978.13, 18,069.26, 12,780.40 and 16,210.63. Their mean was 18,009.61. The forest uses that value as the previous-day input for June 17 at 11:00. Adding readings from Plant 2 would change the meaning of the target.

### Six saved files in models/

| Purpose | Plant 1 | Plant 2 |
|---|---|---|
| Learned decision trees | rf_model.joblib | plant_2_rf_model.joblib |
| LSTM architecture settings and weights | lstm_model.pth | plant_2_lstm_model.pth |
| Input and output transformations and metadata | lstm_scalers.joblib | plant_2_lstm_scalers.joblib |

The original filenames belong to Plant 1. Each scaler learns means and standard deviations from its own training subset. Mixing scalers between sites changes the meaning of the inputs and outputs. Running the dashboard loads these files. Running a training script replaces the selected plant’s corresponding files.

### Interface, analysis and support

- [app.py](app.py) connects the plant selector to cached processing, forecasting, optimization and evaluation. Clear the Streamlit cache after replacing data or models.
- [data_analysis.ipynb](notebooks/data_analysis.ipynb) records the original Plant 1 analysis. Cells 1–9 explore data, 10–14 engineer features, 15–25 study forest errors and 26–31 examine the LSTM. Section 13 runs a separate two-plant comparison using saved models.
- [requirements.txt](requirements.txt) lists pandas and NumPy for data, Matplotlib and Seaborn for graphs, scikit-learn for the forest and metrics, PyTorch for LSTM, joblib for saved objects, Jupyter for experiments, Streamlit for the interface and OR-Tools for optimization.
- [AI_AGENT_PROJECT_CONTEXT.md](AI_AGENT_PROJECT_CONTEXT.md) records project decisions and measured results. Sections 7 and 17.5 summarize the changes for two plants.
- The virtual environment lives in `.venv`. Git tracks history in `.git`. Python generates compiled caches in `__pycache__`. The `.agents` and `.claude` folders hold development guidance.

## Questions to rehearse

**How did you avoid seeing the future?** Training uses earlier observations, validation selects the best model version and testing measures later predictions. Windows whose answers cross a split boundary are excluded. The LSTM uses historical weather only. It receives no measured future sunlight.

**How was the LSTM trained?** In each of 80 passes, Adam adjusts weights to reduce mean squared error in batches of 32 examples. Dropout randomly suppresses 20% of connections between LSTM layers during training. We save the weights with the lowest validation loss. Plant 1 has 237 training, 46 validation and 106 test windows. Plant 2 has 324, 62 and 124.

**Which model wins on full test days?**

| Site | Method | MAE | RMSE | R² |
|---|---|---:|---:|---:|
| Plant 1 | Persistence | 1,412.07 | 2,768.19 | 0.8780 |
| Plant 1 | Forest | 1,457.44 | 2,594.82 | 0.8928 |
| Plant 1 | Clipped LSTM | **1,297.00** | **2,223.71** | **0.9213** |
| Plant 2 | Persistence | 1,222.14 | 2,161.94 | 0.8364 |
| Plant 2 | Forest | **1,032.17** | **1,953.45** | **0.8664** |
| Plant 2 | Clipped LSTM | 1,235.38 | 2,078.94 | 0.8487 |

MAE averages absolute mistakes. RMSE gives more weight to large errors. R² compares squared errors with predicting the test mean. WAPE divides total absolute error by total absolute measured power. Avoid calling R² a percentage accuracy. The dashboard also displays 100 minus WAPE, floored at zero.

**Why does scheduling still use the LSTM?** It provides a complete 24-hour forecast in one call. The forest is evaluated on historical rows. The Plant 2 results justify testing a forest-based scheduling forecast in further work. On overlapping Plant 2 windows, the forest has lower MAE and the LSTM has lower RMSE.

**What does 100% solar coverage mean?** The default pump needs 4,000 × 2, the EV charger 7,000 × 3 and the washer 2,500 × 2. Total demand is 34,000 native power-unit hours. Both default schedules fit under their forecasts. At 08:00 the pump and washer together need 6,500. If actual supply drops to 5,000, the grid must supply 1,500 for that hour.

**What are the limits?** The data covers only 34 days. Four timestamps can still hide missing inverters. Power units need verification before reporting kWh. The simulation excludes background demand, batteries and tariffs. It does not switch real appliances or prove financial savings. Each model was trained on its own site, so this experiment cannot demonstrate transfer to an unseen plant.
