import pandas as pd
from pathlib import Path

# Project paths
project_root = Path(__file__).resolve().parent.parent
input_file = (
    project_root
    / "data"
    / "processed"
    / "auto_rbi_nifty50_oil_integrated.csv"
)

output_folder = project_root / "results"
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "oil_shock_analysis.csv"

# Load integrated data
df = pd.read_csv(input_file)
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)

oil_col = "OPEC_Basket_USD_per_Barrel"

# Calculate daily oil price percentage change
df["Oil_Return_Pct"] = df[oil_col].pct_change() * 100

# Define oil shocks as changes beyond 2 standard deviations
oil_mean = df["Oil_Return_Pct"].mean()
oil_std = df["Oil_Return_Pct"].std()

df["Oil_Shock"] = (
    (df["Oil_Return_Pct"] - oil_mean).abs() > 2 * oil_std
)

# Find NIFTY Auto return column
possible_auto_cols = [
    col for col in df.columns
    if "auto" in col.lower() and "return" in col.lower()
]

print("Possible NIFTY Auto return columns:", possible_auto_cols)

# Save all data with oil shock indicators
df.to_csv(output_file, index=False)

# Show shock-day summary
shock_days = df[df["Oil_Shock"]].copy()

print("\nOil shock analysis completed.")
print("Total market observations:", len(df))
print("Oil shock days:", len(shock_days))
print("Average oil daily change (%):", round(oil_mean, 4))
print("Standard deviation (%):", round(oil_std, 4))

print("\nLargest oil movements:")
print(
    df.loc[df["Oil_Return_Pct"].abs().nlargest(10).index,
           ["Date", oil_col, "Oil_Return_Pct"]]
)

print("\nOil shock dates:")
print(shock_days[["Date", "Oil_Return_Pct"]])

print("\nSaved results to:", output_file)