
from pathlib import Path
import pandas as pd

# Find the project folder and raw data files
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "rawData"

print("PROJECT:", ROOT)
print("DATA FOLDER EXISTS:", DATA_DIR.exists())

files = list(DATA_DIR.glob("*"))

for file in files:
    if file.suffix.lower() not in [".csv", ".xlsx", ".xls"]:
        continue

    print("\n" + "=" * 60)
    print("FILE:", file.name)

    try:
        if file.suffix.lower() == ".csv":
            df = pd.read_csv(file)
        else:
            excel = pd.ExcelFile(file)
            print("SHEETS:", excel.sheet_names)
            df = pd.read_excel(file, sheet_name=excel.sheet_names[0],
                               header=None)

        print("SHAPE (rows, columns):", df.shape)
        print("\nFIRST 10 ROWS:")
        print(df.head(10).to_string(index=False))
        print("\nMISSING VALUES PER COLUMN:")
        print(df.isna().sum().to_string())
        print("\nDUPLICATE ROWS:", df.duplicated().sum())

    except Exception as e:
        print("ERROR:", e)

print("\nInspection complete.")
