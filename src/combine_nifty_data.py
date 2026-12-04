from pathlib import Path
import pandas as pd

# Find the project folders
ROOT = Path(__file__).resolve().parents[1]
CHUNKS_DIR = ROOT / "data" / "rawData" / "nifty_auto_chunks"
OUT_DIR = ROOT / "data" / "processed"

# Find all CSV files in the chunks folder
files = list(CHUNKS_DIR.glob("*.csv"))

print("CSV files found:", len(files))
for file in files:
    print("-", file.name)

if not files:
    raise FileNotFoundError("No CSV files found in nifty_auto_chunks.")

# Read and stack all CSV files
frames = []

for file in files:
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip()

    # Standardise dates
    df["Date"] = pd.to_datetime(
        df["Date"], format="%d-%b-%Y", errors="raise"
    )

    frames.append(df)

combined = pd.concat(frames, ignore_index=True)

# Sort by date and remove overlapping dates
combined = combined.sort_values("Date")
combined = combined.drop_duplicates(subset=["Date"], keep="last")
combined = combined.reset_index(drop=True)

# Calculate returns across the full history
combined["daily_return_pct"] = combined["Close"].pct_change() * 100

# Save the combined table
OUT_DIR.mkdir(parents=True, exist_ok=True)
output = OUT_DIR / "nifty_auto_2022_onward.csv"
combined.to_csv(output, index=False)

print("\nCOMBINATION COMPLETE")
print("Saved to:", output)
print("Rows:", len(combined))
print("Date range:", combined["Date"].min(), "to", combined["Date"].max())
print("Duplicate dates:", combined["Date"].duplicated().sum())