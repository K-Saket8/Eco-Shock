
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "rawData"
PROCESSED_DIR = ROOT / "data" / "processed"

rbi_file = next(RAW_DIR.glob("*.xlsx"))
clean_file = PROCESSED_DIR / "rbi_policy_rates_clean.csv"

# Read the original RBI worksheet without interpreting headings as headers.
raw = pd.read_excel(rbi_file, header=None)
clean = pd.read_csv(clean_file)

# Extract dated rows and the original Repo column (column index 3).
raw_dates = pd.to_datetime(raw.iloc[:, 1], errors="coerce")
repo_source = raw.iloc[:, 3].astype("string").str.strip()

check = pd.DataFrame({
    "effective_date": raw_dates,
    "repo_original": repo_source
})

check = check.dropna(subset=["effective_date"]).copy()
check["repo_original"] = check["repo_original"].replace(
    {"-": pd.NA, "": pd.NA}
)
check["repo_original"] = pd.to_numeric(
    check["repo_original"], errors="coerce"
)
check = check.sort_values("effective_date")

# Show dated rows where the original Repo cell was a dash.
print("\nORIGINAL RBI ROWS WHERE REPO WAS '-'")
print(
    check.loc[
        check["repo_original"].isna(),
        ["effective_date", "repo_original"]
    ].tail(20).to_string(index=False)
)

# Compare selected recent original entries with the cleaned series.
print("\nRECENT ORIGINAL RBI REPO ENTRIES")
print(
    check.loc[
        check["effective_date"].between("2025-10-01", "2026-10-01"),
        ["effective_date", "repo_original"]
    ].to_string(index=False)
)

print("\nCLEANED RBI REPO HISTORY IN THE SAME PERIOD")
print(
    clean.loc[
        clean["effective_date"].between("2025-10-01", "2026-10-01"),
        ["effective_date", "repo_rate_pct"]
    ].to_string(index=False)
)
