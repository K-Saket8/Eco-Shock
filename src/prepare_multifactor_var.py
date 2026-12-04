
import pandas as pd

# Load the integrated dataset
input_file = (
    "data/processed/"
    "auto_rbi_nifty50_oil_fx_cpi_bond_integrated.csv"
)

df = pd.read_csv(input_file)
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)

# 1. RBI repo-rate change (percentage points)
df["repo_change"] = df["repo_rate_change_pp"]

# 2. Crude oil daily percentage change
df["oil_change_pct"] = (
    df["OPEC_Basket_USD_per_Barrel"].pct_change() * 100
)

# 3. USD/INR daily percentage change
df["fx_change_pct"] = (
    df["USD_INR_Rate"].pct_change() * 100
)

# 4. CPI monthly percentage change
# Repeated daily CPI values produce zero changes.
# Only dates with a new CPI observation get a change.
cpi_new = df["India_CPI_Index"].ne(
    df["India_CPI_Index"].shift()
)
df["cpi_change_pct"] = (
    df["India_CPI_Index"].pct_change() * 100
).where(cpi_new, 0).fillna(0)

# 5. 10-year bond yield monthly change (percentage points)
bond_new = df["India_10Y_Bond_Yield_Pct"].ne(
    df["India_10Y_Bond_Yield_Pct"].shift()
)
df["bond_yield_change_pp"] = (
    df["India_10Y_Bond_Yield_Pct"].diff()
).where(bond_new, 0).fillna(0)

# Market returns
df["auto_return_pct"] = df["daily_return_pct"]
df["nifty50_return_pct"] = df["nifty50_return_pct"]

# Select model variables
columns = [
    "Date",
    "repo_change",
    "oil_change_pct",
    "fx_change_pct",
    "cpi_change_pct",
    "bond_yield_change_pp",
    "auto_return_pct",
    "nifty50_return_pct",
]

model_df = df[columns].copy()

# Save prepared data
output_file = "data/processed/multifactor_var_data.csv"
model_df.to_csv(output_file, index=False)

print("Prepared data saved:", output_file)
print("Shape:", model_df.shape)
print("\nMissing values:")
print(model_df.isna().sum())
print("\nFirst five rows:")
print(model_df.head().to_string(index=False))
