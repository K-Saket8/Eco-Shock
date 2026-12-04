
from pathlib import Path
import pandas as pd

# 1. Locate project folders
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "rawData"
OUT_DIR = ROOT / "data" / "processed"

OUT_DIR.mkdir(parents=True, exist_ok=True)

# 2. Find the input files
rbi_files = list(RAW_DIR.glob("*.xlsx"))
nifty_files = list(RAW_DIR.glob("*.csv"))

if len(rbi_files) != 1 or len(nifty_files) != 1:
    raise FileNotFoundError(
        "Expected exactly one RBI .xlsx file and one Nifty .csv file "
        f"in {RAW_DIR}. Found {len(rbi_files)} Excel and "
        f"{len(nifty_files)} CSV files."
    )

# --------------------------------------------------
# 3. CLEAN RBI POLICY-RATE DATA
# --------------------------------------------------
rbi_raw = pd.read_excel(rbi_files[0], header=None)

# Columns identified from our inspection:
# 1 = effective date, 2 = bank rate, 3 = repo rate,
# 4 = reverse repo, 5 = SDF, 6 = MSF, 7 = CRR, 8 = SLR.
rbi = rbi_raw.iloc[:, 1:9].copy()

rbi.columns = [
    "effective_date",
    "bank_rate_pct",
    "repo_rate_pct",
    "reverse_repo_rate_pct",
    "sdf_rate_pct",
    "msf_rate_pct",
    "crr_pct",
    "slr_pct",
]

# Report headings have no valid date, so remove those rows.
rbi["effective_date"] = pd.to_datetime(
    rbi["effective_date"], errors="coerce"
)
rbi = rbi.dropna(subset=["effective_date"]).copy()

# Convert numbers to numeric values.
# Dashes and other non-numeric entries become missing values,
# NOT zero.
rate_columns = [
    "bank_rate_pct",
    "repo_rate_pct",
    "reverse_repo_rate_pct",
    "sdf_rate_pct",
    "msf_rate_pct",
    "crr_pct",
    "slr_pct",
]

for col in rate_columns:
    rbi[col] = pd.to_numeric(rbi[col], errors="coerce")

# Remove exact duplicate records and sort chronologically.
rbi = rbi.drop_duplicates()
rbi = rbi.sort_values("effective_date")

# Multiple rate entries may exist on one date.
# Combine them by taking the last available non-missing value
# for each rate on that date.
rbi = (
    rbi.groupby("effective_date", as_index=False)[rate_columns]
    .last()
    .sort_values("effective_date")
)

# A dash means that rate was not specified as changing on
# that row. Carry the last known rate forward through time.
# Leading unknown values remain missing.
rbi[rate_columns] = rbi[rate_columns].ffill()

rbi.to_csv(OUT_DIR / "rbi_policy_rates_clean.csv", index=False)

# --------------------------------------------------
# 4. CLEAN NIFTY AUTO MARKET DATA
# --------------------------------------------------
nifty = pd.read_csv(nifty_files[0])

# Remove unwanted spaces from column names.
nifty.columns = nifty.columns.str.strip()

# Parse dates such as 01-OCT-2026.
nifty["Date"] = pd.to_datetime(
    nifty["Date"], format="%d-%b-%Y", errors="coerce"
)

nifty = nifty.dropna(subset=["Date"]).copy()

# Convert market measurements to numeric values.
market_columns = [
    "Open", "High", "Low", "Close",
    "Shares Traded", "Turnover (₹ Cr)"
]

for col in market_columns:
    nifty[col] = pd.to_numeric(nifty[col], errors="coerce")

# Sort oldest to newest and remove exact duplicate records.
nifty = (
    nifty.drop_duplicates()
    .sort_values("Date")
    .reset_index(drop=True)
)

# Daily percentage change in closing index value.
nifty["daily_return_pct"] = nifty["Close"].pct_change() * 100

nifty.to_csv(OUT_DIR / "nifty_auto_clean.csv", index=False)

# --------------------------------------------------
# 5. REPORT THE RESULTS
# --------------------------------------------------
print("\nCLEANING COMPLETE")
print("Output folder:", OUT_DIR)

for filename in [
    "rbi_policy_rates_clean.csv",
    "nifty_auto_clean.csv",
]:
    df = pd.read_csv(OUT_DIR / filename)
    print(f"\n{filename}")
    print("Rows:", len(df))
    print("Columns:", list(df.columns))

    date_col = "effective_date" if "effective_date" in df.columns else "Date"
    print("Date range:", df[date_col].min(), "to", df[date_col].max())
    print("Duplicate rows:", df.duplicated().sum())
