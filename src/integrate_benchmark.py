
from pathlib import Path
import pandas as pd

# Locate the project and its processed-data folder.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

# Load the existing Auto + RBI dataset and the Nifty 50 dataset.
auto_rbi = pd.read_csv(DATA_DIR / "nifty_auto_rbi_integrated.csv")
nifty50 = pd.read_csv(DATA_DIR / "nifty_50_2022_onward.csv")

# Convert dates to a consistent format.
auto_rbi["Date"] = pd.to_datetime(
    auto_rbi["Date"], format="%Y-%m-%d", errors="raise"
)
nifty50["Date"] = pd.to_datetime(
    nifty50["Date"], format="%Y-%m-%d", errors="raise"
)

# Keep only the Nifty 50 columns needed for comparison.
nifty50 = nifty50[["Date", "Close", "daily_return_pct"]].copy()

# Rename columns so their meanings remain clear after the join.
nifty50 = nifty50.rename(columns={
    "Close": "nifty50_close",
    "daily_return_pct": "nifty50_return_pct"
})

# Match both datasets by trading date.
combined = auto_rbi.merge(
    nifty50,
    on="Date",
    how="inner",
    validate="one_to_one"
)

# Compare Auto returns with broad-market returns.
combined["auto_minus_nifty50_return_pct"] = (
    combined["daily_return_pct"] - combined["nifty50_return_pct"]
)

# Save as a new file; preserve the original datasets.
output_file = DATA_DIR / "auto_rbi_nifty50_integrated.csv"
combined.to_csv(output_file, index=False)

# Report basic checks so we can verify the result.
print("BENCHMARK INTEGRATION COMPLETE")
print("Rows in combined dataset:", len(combined))
print("Date range:", combined["Date"].min(), "to", combined["Date"].max())
print("Duplicate dates:", combined["Date"].duplicated().sum())
print(
    "Missing Nifty 50 returns:",
    combined["nifty50_return_pct"].isna().sum()
)
print(
    "Missing return differences:",
    combined["auto_minus_nifty50_return_pct"].isna().sum()
)
print("Saved to:", output_file)
print("\nSample rows:")
print(
    combined[
        [
            "Date",
            "daily_return_pct",
            "nifty50_return_pct",
            "repo_rate_pct",
            "auto_minus_nifty50_return_pct"
        ]
    ].head()
)
