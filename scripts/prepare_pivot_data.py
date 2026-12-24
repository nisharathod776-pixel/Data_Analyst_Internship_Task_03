
from pathlib import Path
import pandas as pd
import numpy as np

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "retail-sales-cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "output"
    / "pivot_ready_data.csv"
)

# Load cleaned data
df = pd.read_csv(INPUT_FILE)

# Prepare data types
df["date"] = pd.to_datetime(
    df["date"],
    errors="raise"
)

# Validate return indicator
if not df["returned"].isin([0, 1]).all():
    raise ValueError("Invalid return indicator.")

# Create month field
df["month"] = df["date"].dt.strftime("%Y-%m")

# Calculate profitability fields
df["net_sales"] = np.where(
    df["returned"] == 0,
    df["quantity"] * df["unit_price"],
    0
)

df["net_cost"] = np.where(
    df["returned"] == 0,
    df["quantity"] * df["unit_cost"],
    0
)

df["gross_profit"] = (
    df["net_sales"] - df["net_cost"]
)

# Select columns for Excel
pivot_data = df[
    [
        "order_id",
        "date",
        "month",
        "region",
        "category",
        "quantity",
        "unit_price",
        "unit_cost",
        "returned",
        "net_sales",
        "net_cost",
        "gross_profit"
    ]
].copy()

# Validate totals
total_sales = pivot_data["net_sales"].sum()
total_profit = pivot_data["gross_profit"].sum()

assert len(pivot_data) == 483
assert np.isclose(total_sales, 699180.00)
assert np.isclose(total_profit, 244662.88)

# Export CSV
pivot_data.to_csv(
    OUTPUT_FILE,
    index=False,
    date_format="%Y-%m-%d"
)

print("PIVOT DATA PREPARATION SUCCESSFUL")
print("Transactions:", len(pivot_data))
print("Net Sales:", round(total_sales, 2))
print("Gross Profit:", round(total_profit, 2))
print("Output:", OUTPUT_FILE)
