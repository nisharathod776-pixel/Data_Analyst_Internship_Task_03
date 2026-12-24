from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "processed" / "retail-sales-cleaned.csv"

df = pd.read_csv(DATA_FILE)

print("\n========== DATASET OVERVIEW ==========")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

print("\n========== DATA TYPES ==========")
print(df.dtypes)

print("\n========== FIRST FIVE RECORDS ==========")
print(df.head().to_string(index=False))

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print("Duplicates:", df.duplicated().sum())

print("\n========== RETURN VALUES ==========")
print(df["returned"].value_counts(dropna=False))

print("\n========== DATE RANGE ==========")
dates = pd.to_datetime(df["date"], errors="coerce")
print("Earliest date:", dates.min())
print("Latest date:", dates.max())
print("Invalid dates:", dates.isna().sum())

print("\n========== INSPECTION COMPLETED ==========")