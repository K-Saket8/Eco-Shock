import xml.etree.ElementTree as ET
import pandas as pd
from pathlib import Path

# Project folders
project_root = Path(__file__).resolve().parent.parent
xml_file = project_root / "data" / "rawData" / "basketDayArchives.xml"
output_file = project_root / "data" / "processed" / "opec_basket_daily.csv"

# Read the XML file
tree = ET.parse(xml_file)
root = tree.getroot()

# Extract daily oil prices
rows = []

for item in root:
    date = item.attrib.get("data")
    price = item.attrib.get("val")

    if date and price:
        rows.append({
            "Date": date,
            "OPEC_Basket_USD_per_Barrel": float(price)
        })

# Convert to DataFrame
df = pd.DataFrame(rows)

# Clean and sort
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").drop_duplicates(subset="Date")

# Save CSV
output_file.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_file, index=False)

print(f"Oil data saved to: {output_file}")
print(f"Rows: {len(df)}")
print(df.head())
print(df.tail())

print("\nOil data date range:")
print(df["Date"].min(), "to", df["Date"].max())


