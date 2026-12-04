
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"

# Load the six repo-rate changes identified in the previous step.
events = pd.read_csv(
    DATA_DIR / "rbi_repo_rate_change_events.csv",
    parse_dates=["effective_date"]
)

# Announcement dates checked against published policy reports.
verified_dates = pd.DataFrame({
    "effective_date": pd.to_datetime([
        "2022-12-07",
        "2023-02-08",
        "2025-02-07",
        "2025-04-09",
        "2025-06-06",
        "2025-12-05"
    ]),
    "announcement_date": pd.to_datetime([
        "2022-12-07",
        "2023-02-08",
        "2025-02-07",
        "2025-04-09",
        "2025-06-06",
        "2025-12-05"
    ]),
    "date_verification_status": ["checked"] * 6
})

# Attach the announcement dates to the existing event records.
verified = events.merge(
    verified_dates,
    on="effective_date",
    how="left",
    validate="one_to_one"
)

# Save a separate output file; keep the original unchanged.
output_file = DATA_DIR / "rbi_policy_events_verified.csv"
verified.to_csv(output_file, index=False)

print("POLICY DATE VERIFICATION")
print("-" * 35)
print(verified.to_string(index=False))
print("\nEvents without a matched announcement date:",
      verified["announcement_date"].isna().sum())
print("Saved to:", output_file)
