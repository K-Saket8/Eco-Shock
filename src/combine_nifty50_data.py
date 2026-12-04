
from pathlib import Path
import pandas as pd

# Find the project folders
ROOT = Path(__file__).resolve().parents[1]
CHUNKS_DIR = ROOT / "data" / "rawData" / "nifty_50_chunks"
OUT_DIR = ROOT / "data" / "processed"

# Find the downloaded CSV files
files = list(CHUNKS_DIR.glob("*.csv"))
print("CSV files found:", len(files))

if not files:
    raise FileNotFoundError(f"No CSV files found in {CHUNKS_DIR}")

frames = []

for file in files:
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip()

    if "Date" not in df.columns:
        raise ValueError(f"'Date' column missing in {file.name}")

    df["Date"] = pd.to_datetime(
        df["Date"], format="%d-%b-%Y", errors="raise"
    )
    frames.append(df)

# Stack all files vertically (like SQL UNION ALL)
combined = pd.concat(frames, ignore_index=True)

print("Rows before removing duplicate dates:", len(combined))

# Sort chronologically and keep one row per trading date
combined = (
    combined.sort_values("Date")
    .drop_duplicates(subset=["Date"], keep="last")
    .reset_index(drop=True)
)

# Recalculate daily returns over the complete history
combined["daily_return_pct"] = combined["Close"].pct_change() * 100

# Save the combined dataset
OUT_DIR.mkdir(parents=True, exist_ok=True)
output = OUT_DIR / "nifty_50_2022_onward.csv"
combined.to_csv(output, index=False)

print("\nCOMBINATION COMPLETE")
print("Saved to:", output)
print("Rows:", len(combined))
print("Date range:", combined["Date"].min(), "to", combined["Date"].max())
print("Duplicate dates:", combined["Date"].duplicated().sum())
