
from pathlib import Path
import pandas as pd
from statsmodels.tsa.stattools import adfuller

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"

df = pd.read_csv(
    DATA_DIR / "var_model_data.csv",
    parse_dates=["Date"]
).sort_values("Date")

# Create the daily change in the repo rate.
df["repo_rate_change_pp"] = df["repo_rate_pct"].diff()

# Test the original variables and the repo-rate change.
series_to_test = {
    "Repo rate level": df["repo_rate_pct"],
    "Repo rate change": df["repo_rate_change_pp"],
    "Nifty Auto returns": df["nifty_auto_return_pct"],
    "Nifty 50 returns": df["nifty50_return_pct"],
}

print("VAR STATIONARITY CHECK")
print("-" * 45)
print("ADF test null hypothesis: the series has a unit root.")
print("A p-value below 0.05 is evidence against that null.\n")

for name, series in series_to_test.items():
    values = series.dropna()

    result = adfuller(values, autolag="AIC")

    print(name)
    print(f"  ADF statistic: {result[0]:.4f}")
    print(f"  p-value:       {result[1]:.4f}")
    print(f"  Lags used:     {result[2]}")
    print(f"  Observations:  {result[3]}")
    print()

print("Note: the test is not definitive, especially for the")
print("repo rate, which changes infrequently in this sample.")
