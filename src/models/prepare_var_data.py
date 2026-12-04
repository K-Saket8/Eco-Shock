
from pathlib import Path
import pandas as pd

# Find the project folders.
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"

# Load the integrated dataset we already validated.
df = pd.read_csv(
    DATA_DIR / "auto_rbi_nifty50_integrated.csv",
    parse_dates=["Date"]
)

# Keep the variables needed for our initial VAR.
var_data = df[
    [
        "Date",
        "repo_rate_pct",
        "daily_return_pct",
        "nifty50_return_pct"
    ]
].copy()

# Rename columns to make their meanings clear.
var_data = var_data.rename(columns={
    "repo_rate_pct": "repo_rate_pct",
    "daily_return_pct": "nifty_auto_return_pct"
})

# Sort chronologically and remove rows without required values.
var_data = var_data.sort_values("Date").reset_index(drop=True)

required_columns = [
    "repo_rate_pct",
    "nifty_auto_return_pct",
    "nifty50_return_pct"
]
var_data = var_data.dropna(subset=required_columns)

# Save a separate modelling dataset.
output_file = DATA_DIR / "var_model_data.csv"
var_data.to_csv(output_file, index=False)

print("VAR DATA PREPARATION COMPLETE")
print("-" * 35)
print("Rows:", len(var_data))
print("Date range:", var_data["Date"].min(), "to", var_data["Date"].max())
print("\nMissing values:")
print(var_data[required_columns].isna().sum())
print("\nRepo-rate changes:", var_data["repo_rate_pct"].diff().ne(0).sum())
print("\nSaved to:", output_file)
print("\nSample rows:")
print(var_data.head())
