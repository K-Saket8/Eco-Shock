import pandas as pd
from pathlib import Path

# Project paths
project_root = Path(__file__).resolve().parent.parent
processed_folder = project_root / "data" / "processed"
raw_folder = project_root / "data" / "rawData"

# Input files
market_file = (
    processed_folder
    / "auto_rbi_nifty50_oil_fx_cpi_integrated.csv"
)
bond_file = raw_folder / "india_10y_bond_yield.csv"

# Output file
output_file = (
    processed_folder
    / "auto_rbi_nifty50_oil_fx_cpi_bond_integrated.csv"
)

# Load datasets
market_df = pd.read_csv(market_file)
bond_df = pd.read_csv(bond_file)

# Convert dates
market_df["Date"] = pd.to_datetime(market_df["Date"])
bond_df["observation_date"] = pd.to_datetime(
    bond_df["observation_date"]
)

# Create monthly matching key
market_df["Month"] = market_df["Date"].dt.to_period("M")
bond_df["Month"] = bond_df["observation_date"].dt.to_period("M")

# Rename yield column
bond_df = bond_df.rename(columns={
    "INDIRLTLT01STM": "India_10Y_Bond_Yield_Pct"
})

# Keep one yield value per month
bond_df = bond_df[
    ["Month", "India_10Y_Bond_Yield_Pct"]
].drop_duplicates(subset="Month")

# Merge bond yield into market data
merged_df = pd.merge(
    market_df,
    bond_df,
    on="Month",
    how="left"
)

# Fill any missing values using previous available value
merged_df = merged_df.sort_values("Date")
merged_df["India_10Y_Bond_Yield_Pct"] = (
    merged_df["India_10Y_Bond_Yield_Pct"].ffill()
)

# Remove helper column
merged_df = merged_df.drop(columns=["Month"])

# Save integrated dataset
merged_df.to_csv(output_file, index=False)

# Show results
print("Bond yield data integrated!")
print("Rows:", len(merged_df))
print(
    "Missing bond yields:",
    merged_df["India_10Y_Bond_Yield_Pct"].isna().sum()
)
print("Saved to:", output_file)

print(
    merged_df[
        ["Date", "India_10Y_Bond_Yield_Pct"]
    ].head()
)