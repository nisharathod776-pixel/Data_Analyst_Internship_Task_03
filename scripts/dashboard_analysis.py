
from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR / "data" / "processed" / "retail-sales-cleaned.csv"
)

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_FILE)

df["date"] = pd.to_datetime(df["date"], errors="coerce")

if df["date"].isna().any():
    raise ValueError("Invalid dates found in the dataset.")

if not df["returned"].isin([0, 1]).all():
    raise ValueError("Return indicator must contain only 0 or 1.")

# ==========================================
# 3. CREATE ANALYSIS COLUMNS
# ==========================================

df["month"] = df["date"].dt.to_period("M").astype(str)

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

df["gross_profit"] = df["net_sales"] - df["net_cost"]

# ==========================================
# 4. REUSABLE SUMMARY FUNCTION
# ==========================================

def create_summary(data, group_column):

    summary = (
        data.groupby(group_column, as_index=False)
        .agg(
            total_transactions=("order_id", "count"),
            returned_transactions=("returned", "sum"),
            net_sales=("net_sales", "sum"),
            total_cost=("net_cost", "sum"),
            gross_profit=("gross_profit", "sum")
        )
    )

    summary["gross_margin"] = np.where(
        summary["net_sales"] != 0,
        summary["gross_profit"] / summary["net_sales"] * 100,
        0
    )

    summary["return_rate"] = (
        summary["returned_transactions"]
        / summary["total_transactions"] * 100
    )

    return summary.round({
        "net_sales": 2,
        "total_cost": 2,
        "gross_profit": 2,
        "gross_margin": 2,
        "return_rate": 2
    })


# ==========================================
# 5. MONTHLY ANALYSIS
# ==========================================

monthly = create_summary(df, "month")

monthly = monthly.sort_values("month")

monthly.to_csv(
    OUTPUT_DIR / "monthly_analysis.csv",
    index=False
)

# ==========================================
# 6. CATEGORY ANALYSIS
# ==========================================

category = create_summary(df, "category")

category = category.sort_values("category")

category.to_csv(
    OUTPUT_DIR / "category_analysis.csv",
    index=False
)

# ==========================================
# 7. REGIONAL ANALYSIS
# ==========================================

region = create_summary(df, "region")

region = region.sort_values("region")

region.to_csv(
    OUTPUT_DIR / "region_analysis.csv",
    index=False
)

# ==========================================
# 8. SUMMARY VALIDATION
# ==========================================

print("\n========== MONTHLY ANALYSIS ==========")
print(monthly.to_string(index=False))

print("\n========== CATEGORY ANALYSIS ==========")
print(category.to_string(index=False))

print("\n========== REGIONAL ANALYSIS ==========")
print(region.to_string(index=False))

print("\n========== SUMMARY VALIDATION ==========")

print(
    "Monthly net sales total:",
    round(monthly["net_sales"].sum(), 2)
)

print(
    "Category net sales total:",
    round(category["net_sales"].sum(), 2)
)

print(
    "Region net sales total:",
    round(region["net_sales"].sum(), 2)
)

print(
    "Monthly gross profit total:",
    round(monthly["gross_profit"].sum(), 2)
)

print(
    "Category gross profit total:",
    round(category["gross_profit"].sum(), 2)
)

print(
    "Region gross profit total:",
    round(region["gross_profit"].sum(), 2)
)

# Ensure every grouping reconciles with overall results
expected_sales = 699180.00
expected_profit = 244662.88

for name, result in [
    ("Monthly", monthly),
    ("Category", category),
    ("Region", region)
]:

    sales_pass = np.isclose(
        result["net_sales"].sum(),
        expected_sales,
        atol=0.01
    )

    profit_pass = np.isclose(
        result["gross_profit"].sum(),
        expected_profit,
        atol=0.01
    )

    print(
        f"{name}: Sales={'PASS' if sales_pass else 'FAIL'}, "
        f"Profit={'PASS' if profit_pass else 'FAIL'}"
    )

    if not sales_pass or not profit_pass:
        raise ValueError(f"{name} reconciliation failed.")

print("\nALL DASHBOARD SUMMARIES GENERATED SUCCESSFULLY.")
