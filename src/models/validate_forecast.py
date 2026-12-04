
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Project paths
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Load data
df = pd.read_csv(
    DATA_DIR / "var_model_data.csv",
    parse_dates=["Date"]
).sort_values("Date")

# Create repo-rate changes
df["repo_rate_change_pp"] = df["repo_rate_pct"].diff()

columns = [
    "repo_rate_change_pp",
    "nifty50_return_pct",
    "nifty_auto_return_pct",
]
data = df[columns].dropna().reset_index(drop=True)

# Use the first 80% for training and the final 20% for testing
split = int(len(data) * 0.8)
train = data.iloc[:split]
test = data.iloc[split:]

print(f"Training observations: {len(train)}")
print(f"Testing observations:  {len(test)}")

# Fit VAR(1) using training data only
model = VAR(train)
fitted = model.fit(1)

# Forecast the test period one step at a time.
# After each day, actual observed values become available.
history = train.copy()
var_predictions = []

for i in range(len(test)):
    prediction = fitted.forecast(
        history.iloc[-1:].values,
        steps=1
    )[0]

    var_predictions.append(prediction)
    history = pd.concat(
        [history, test.iloc[[i]]],
        ignore_index=True
    )

var_predictions = np.array(var_predictions)

# Baseline: predict zero daily return and zero repo-rate change
baseline_predictions = np.zeros_like(var_predictions)

# Evaluate Nifty Auto returns (third variable)
actual = test["nifty_auto_return_pct"].to_numpy()
var_auto = var_predictions[:, 2]
baseline_auto = baseline_predictions[:, 2]

var_mae = mean_absolute_error(actual, var_auto)
var_rmse = np.sqrt(mean_squared_error(actual, var_auto))
baseline_mae = mean_absolute_error(actual, baseline_auto)
baseline_rmse = np.sqrt(mean_squared_error(actual, baseline_auto))

print("\nOUT-OF-SAMPLE FORECAST RESULTS")
print("-" * 40)
print(f"VAR(1) MAE:       {var_mae:.6f}")
print(f"Zero baseline MAE:{baseline_mae:.6f}")
print(f"VAR(1) RMSE:      {var_rmse:.6f}")
print(f"Zero baseline RMSE: {baseline_rmse:.6f}")

if var_mae < baseline_mae:
    print("\nVAR(1) has lower MAE than the baseline.")
else:
    print("\nVAR(1) does NOT beat the baseline on MAE.")

# Save actual and predicted auto returns
results = pd.DataFrame({
    "Date": df.loc[data.index[split + 1:], "Date"].to_numpy()
        if False else pd.to_datetime(df["Date"]).iloc[-len(test):].to_numpy(),
    "actual_auto_return_pct": actual,
    "var_predicted_auto_return_pct": var_auto,
    "baseline_predicted_auto_return_pct": baseline_auto,
})
results.to_csv(RESULTS_DIR / "forecast_validation.csv", index=False)

print("\nPredictions saved to results/forecast_validation.csv")
