
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "rawData"
PROCESSED_DIR = ROOT / "data" / "processed"

rbi_file = next(RAW_DIR.glob("*.xlsx"))
rbi_raw = pd.read_excel(rbi_file, header=None)

# Reconstruct repo-rate history directly from the original RBI file.
source = pd.DataFrame({
    "effective_date": pd.to_datetime(
        rbi_raw.iloc[:, 1], errors="coerce"
    ),
    "repo_rate_pct": pd.to_numeric(
        rbi_raw.iloc[:, 3].replace("-", pd.NA),
        errors="coerce"
    )
})

source = source.dropna(subset=["effective_date"])
source = source.sort_values("effective_date")

# Keep rows where the original RBI file explicitly reports a repo rate.
repo_changes = source.dropna(subset=["repo_rate_pct"])
repo_changes = repo_changes.drop_duplicates(
    subset=["effective_date"], keep="last"
)

# Load our integrated data.
merged = pd.read_csv(
    PROCESSED_DIR / "nifty_auto_rbi_integrated.csv"
)
merged["Date"] = pd.to_datetime(merged["Date"])

# Independently assign the latest recorded repo rate on or before
# each Nifty Auto trading date.
expected = pd.merge_asof(
    merged[["Date"]].sort_values("Date"),
    repo_changes.sort_values("effective_date"),
    left_on="Date",
    right_on="effective_date",
    direction="backward"
)

# Compare the reconstructed rates with the integrated rates.
check = merged[["Date", "repo_rate_pct"]].merge(
    expected[["Date", "repo_rate_pct"]],
    on="Date",
    suffixes=("_merged", "_reconstructed")
)

check["matches"] = (
    check["repo_rate_pct_merged"].round(8)
    == check["repo_rate_pct_reconstructed"].round(8)
)

print("TRADING DAYS CHECKED:", len(check))
print("MATCHING RATES:", int(check["matches"].sum()))
print("MISMATCHES:", int((~check["matches"]).sum()))

if (~check["matches"]).any():
    print("\nMISMATCHED DATES:")
    print(
        check.loc[~check["matches"]].to_string(index=False)
    )
else:
    print("\nAll merged rates match the reconstruction from RBI entries.")

print("\nREPO-RATE CHANGES RECORDED IN THE OVERLAP PERIOD:")
print(
    repo_changes.loc[
        repo_changes["effective_date"].between(
            "2025-10-01", "2026-10-01"
        )
    ].to_string(index=False)
)
