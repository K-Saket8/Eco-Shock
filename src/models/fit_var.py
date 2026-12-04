
from pathlib import Path
import pandas as pd
from statsmodels.tsa.api import VAR

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"

# Load the prepared dataset.
df = pd.read_csv(
    DATA_DIR / "var_model_data.csv",
    parse_dates=["Date"]
).sort_values("Date")

# Calculate the daily change in the repo rate.
df["repo_rate_change_pp"] = df["repo_rate_pct"].diff()

# Select the three variables for the VAR.
model_data = df[
    [
        "repo_rate_change_pp",
        "nifty50_return_pct",
        "nifty_auto_return_pct"
    ]
].dropna()

# Select a lag length using the Akaike Information Criterion.
var_model = VAR(model_data)
lag_results = var_model.select_order(maxlags=5)

print("VAR LAG SELECTION")
print(lag_results.summary())

# Use the lag length selected by AIC.
selected_lag = lag_results.selected_orders["aic"]

# Avoid fitting an invalid zero-lag VAR.
if selected_lag is None or selected_lag < 1:
    selected_lag = 1
    print("\nAIC selected zero or no lag; using 1 lag for exploration.")

print("\nSelected lag:", selected_lag)

# Fit the VAR model.
fitted_model = var_model.fit(selected_lag)

print("\nVAR MODEL SUMMARY")
print(fitted_model.summary())

# Save the model summary as a text file.
output_file = DATA_DIR / "var_model_summary.txt"
output_file.write_text(str(fitted_model.summary()), encoding="utf-8")

print("\nSummary saved to:", output_file)
