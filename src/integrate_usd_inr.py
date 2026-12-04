import pandas as pd
from pathlib import Path

# Project paths
project_root = Path(__file__).resolve().parent.parent
processed_folder = project_root / "data" / "processed"
raw_folder = project_root / "data" / "rawData"

# Input files
market_file = processed_folder / "auto_rbi_nifty50_oil_integrated.csv"
fx_file = raw_folder / "usd_inr_daily.csv"

# Output file
output_file = processed_folder / "auto_rbi_nifty50_oil_fx_integrated.csv"

# Load data
market_df = pd.read_csv(market_file)
fx_df = pd.read_csv(fx_file)

# Standardize date columns
market_df["Date"] = pd.to_datetime(market_df["Date"])
fx_df["date"] = pd.to_datetime(fx_df["date"])

# Rename exchange-rate columns
fx_df = fx_df.rename(columns={
    "date": "Date",
    "inr_per_usd": "USD_INR_Rate"
})

# Merge by date, keeping all market dates
merged_df = pd.merge(
    market_df,
    fx_df[["Date", "USD_INR_Rate"]],
    on="Date",
    how="left"
)

# Fill missing values with the previous available exchange rate
merged_df = merged_df.sort_values("Date")
merged_df["USD_INR_Rate"] = merged_df["USD_INR_Rate"].ffill()

# Save integrated dataset
merged_df.to_csv(output_file, index=False)

# Print results
print("USD/INR data integrated!")
print("Rows:", len(merged_df))
print("Missing exchange rates:", merged_df["USD_INR_Rate"].isna().sum())
print("Saved to:", output_file)

print(merged_df[["Date", "USD_INR_Rate"]].head())