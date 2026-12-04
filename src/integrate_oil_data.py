import pandas as pd
from pathlib import Path

# Project folders
project_root = Path(__file__).resolve().parent.parent
processed_folder = project_root / "data" / "processed"

# Input files
market_file = processed_folder / "auto_rbi_nifty50_integrated.csv"
oil_file = processed_folder / "opec_basket_daily.csv"

# Output file
output_file = processed_folder / "auto_rbi_nifty50_oil_integrated.csv"

# Load datasets
market_df = pd.read_csv(market_file)
oil_df = pd.read_csv(oil_file)

# Convert dates to datetime format
market_df["Date"] = pd.to_datetime(market_df["Date"])
oil_df["Date"] = pd.to_datetime(oil_df["Date"])

# Merge oil prices into market data by date
merged_df = pd.merge(
    market_df,
    oil_df,
    on="Date",
    how="left"
)

# Sort by date
merged_df = merged_df.sort_values("Date")
merged_df["OPEC_Basket_USD_per_Barrel"] = (
    merged_df["OPEC_Basket_USD_per_Barrel"].ffill()
)

# Save integrated dataset
merged_df.to_csv(output_file, index=False)

# Show results
print("Oil data successfully integrated!")
print(f"Rows: {len(merged_df)}")
print(f"Missing oil prices: {merged_df['OPEC_Basket_USD_per_Barrel'].isna().sum()}")
print(f"Saved to: {output_file}")

print(merged_df[["Date", "OPEC_Basket_USD_per_Barrel"]].head())