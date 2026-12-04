import pandas as pd
from pathlib import Path

# Project paths
project_root = Path(__file__).resolve().parent.parent
processed_folder = project_root / "data" / "processed"
raw_folder = project_root / "data" / "rawData"

# Input files
market_file = processed_folder / "auto_rbi_nifty50_oil_fx_integrated.csv"
cpi_file = raw_folder / "india_cpi.csv"

# Output file
output_file = processed_folder / "auto_rbi_nifty50_oil_fx_cpi_integrated.csv"

# Load data
market_df = pd.read_csv(market_file)
cpi_df = pd.read_csv(cpi_file)

# Convert market dates and create monthly matching key
market_df["Date"] = pd.to_datetime(market_df["Date"])
market_df["Month"] = market_df["Date"].dt.to_period("M")

# Convert CPI month to matching monthly key
cpi_df["Month"] = pd.PeriodIndex(cpi_df["month"], freq="M")

# Rename CPI column
cpi_df = cpi_df.rename(columns={
    "index": "India_CPI_Index"
})

# Merge CPI into market data by month
merged_df = pd.merge(
    market_df,
    cpi_df[["Month", "India_CPI_Index"]],
    on="Month",
    how="left"
)

# Remove helper column
merged_df = merged_df.drop(columns=["Month"])

# Save integrated dataset
merged_df.to_csv(output_file, index=False)

# Show results
print("CPI data integrated!")
print("Rows:", len(merged_df))
print("Missing CPI values:", merged_df["India_CPI_Index"].isna().sum())
print("Saved to:", output_file)

print(merged_df[["Date", "India_CPI_Index"]].head())