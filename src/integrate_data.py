
from pathlib import Path
import pandas as pd

# 1. Locate the project and processed-data folder
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

# 2. Load the cleaned datasets
rbi = pd.read_csv(DATA_DIR / "rbi_policy_rates_clean.csv")
nifty = pd.read_csv(DATA_DIR / "nifty_auto_2022_onward.csv")

# 3. Parse dates into proper datetime values
rbi["effective_date"] = pd.to_datetime(
    rbi["effective_date"], format="%Y-%m-%d", errors="raise"
)
nifty["Date"] = pd.to_datetime(
    nifty["Date"], format="%Y-%m-%d", errors="raise"
)

# 4. Keep only the RBI date and repo-rate columns we need
rbi = rbi[["effective_date", "repo_rate_pct"]].copy()

# 5. Sort both datasets chronologically
rbi = rbi.sort_values("effective_date")
nifty = nifty.sort_values("Date")

# 6. Attach the most recent repo rate effective on each trading date
combined = pd.merge_asof(
    nifty,
    rbi,
    left_on="Date",
    right_on="effective_date",
    direction="backward"
)

# 7. Calculate the change in repo rate between trading observations
combined["repo_rate_change_pp"] = combined["repo_rate_pct"].diff()

# 8. Save the integrated dataset separately
output_file = DATA_DIR / "nifty_auto_rbi_integrated.csv"
combined.to_csv(output_file, index=False)

# 9. Validate and display the result
print("Saved to:", output_file)
print("Rows:", len(combined))
print("Date range:", combined["Date"].min(), "to", combined["Date"].max())
print("Missing repo rates:", combined["repo_rate_pct"].isna().sum())

print("\nSelected columns:")
print(
    combined[
        ["Date", "Close", "daily_return_pct",
         "repo_rate_pct", "repo_rate_change_pp"]
    ].head(10).to_string(index=False)
)
