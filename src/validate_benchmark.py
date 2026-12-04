
from pathlib import Path
import pandas as pd

# Locate the integrated dataset.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
FILE = DATA_DIR / "auto_rbi_nifty50_integrated.csv"

df = pd.read_csv(FILE)
df["Date"] = pd.to_datetime(df["Date"], errors="raise")

print("BENCHMARK DATA VALIDATION")
print("-" * 35)

# 1. Check dataset size and date coverage.
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Date range:", df["Date"].min(), "to", df["Date"].max())

# 2. Check whether dates are unique and sorted.
print("Duplicate dates:", df["Date"].duplicated().sum())
print("Dates sorted:", df["Date"].is_monotonic_increasing)

# 3. Check missing values in important columns.
important_columns = [
    "daily_return_pct",
    "nifty50_return_pct",
    "repo_rate_pct",
    "auto_minus_nifty50_return_pct"
]

print("\nMissing values in important columns:")
print(df[important_columns].isna().sum())

# 4. Check whether the return difference was calculated correctly.
expected_difference = (
    df["daily_return_pct"] - df["nifty50_return_pct"]
)

valid_rows = expected_difference.notna() & (
    df["auto_minus_nifty50_return_pct"].notna()
)

if valid_rows.any():
    max_error = (
        expected_difference[valid_rows]
        - df.loc[valid_rows, "auto_minus_nifty50_return_pct"]
    ).abs().max()
else:
    max_error = float("nan")

print("\nMaximum return-difference calculation error:", max_error)

# 5. Check that repo rates are available and plausible as data.
print("Missing repo rates:", df["repo_rate_pct"].isna().sum())
print("Repo rate minimum:", df["repo_rate_pct"].min())
print("Repo rate maximum:", df["repo_rate_pct"].max())

# 6. Show a final status for the basic structural checks.
basic_checks_pass = (
    len(df) > 0
    and df["Date"].is_unique
    and df["Date"].is_monotonic_increasing
    and df["repo_rate_pct"].notna().all()
    and (pd.isna(max_error) or max_error < 1e-9)
)

print("\nBASIC STRUCTURAL CHECKS:", "PASSED" if basic_checks_pass else "FAILED")
