
from pathlib import Path
import pandas as pd

# Locate the project and cleaned RBI dataset.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

rbi = pd.read_csv(DATA_DIR / "rbi_policy_rates_clean.csv")

# Convert dates and sort from oldest to newest.
rbi["effective_date"] = pd.to_datetime(
    rbi["effective_date"], errors="raise"
)
rbi = rbi.sort_values("effective_date").reset_index(drop=True)

# Calculate the change in repo rate, in percentage points.
rbi["repo_rate_change_pp"] = rbi["repo_rate_pct"].diff()

# Keep dates where the repo rate actually changed.
events = rbi.loc[
    rbi["repo_rate_change_pp"].notna()
    & (rbi["repo_rate_change_pp"] != 0),
    ["effective_date", "repo_rate_pct", "repo_rate_change_pp"]
].copy()

# Restrict the events to our market-data study period.
start_date = pd.Timestamp("2022-10-01")
end_date = pd.Timestamp("2026-09-30")

events = events.loc[
    events["effective_date"].between(start_date, end_date)
].reset_index(drop=True)

# Save the event list without changing the original data.
output_file = DATA_DIR / "rbi_repo_rate_change_events.csv"
events.to_csv(output_file, index=False)

print("REPO-RATE EVENT EXTRACTION")
print("-" * 35)
print("Events found:", len(events))
print("\nEvents:")
print(events.to_string(index=False))
print("\nSaved to:", output_file)
