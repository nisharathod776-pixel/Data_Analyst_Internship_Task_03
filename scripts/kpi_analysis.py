
from pathlib import Path
import pandas as pd
import numpy as np

# ------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR / "data" / "processed" / "retail-sales-cleaned.csv"
)

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# ------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------

df = pd.read_csv(DATA_FILE)

# Convert date column into datetime format
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# ------------------------------------------------
# 3. VALIDATE RETURN INDICATOR
# ------------------------------------------------

if not df["returned"].isin([0, 1]).all():
    raise ValueError("Invalid return indicator. Expected only 0 or 1.")

# ------------------------------------------------
# 4. CALCULATE SALES AND COST
# ------------------------------------------------

df["calculated_sales"] = np.where(
    df["returned"] == 0,
    df["quantity"] * df["unit_price"],
    0
)

df["calculated_cost"] = np.where(
    df["returned"] == 0,
    df["quantity"] * df["unit_cost"],
    0
)

# Verify existing sales_amount against calculated sales
sales_check = np.isclose(
    df["sales_amount"],
    df["calculated_sales"],
    atol=0.01
)

if not sales_check.all():
    raise ValueError(
        "Sales reconciliation failed. Check sales_amount values."
    )

# ------------------------------------------------
# 5. CALCULATE MANAGEMENT KPIs
# ------------------------------------------------

total_transactions = len(df)

returned_transactions = int(
    (df["returned"] == 1).sum()
)

net_sales = df["calculated_sales"].sum()

total_cost = df["calculated_cost"].sum()

gross_profit = net_sales - total_cost

gross_margin = (
    gross_profit / net_sales * 100
    if net_sales else 0
)

return_rate = (
    returned_transactions / total_transactions * 100
    if total_transactions else 0
)

# ------------------------------------------------
# 6. DISPLAY RESULTS
# ------------------------------------------------

print("\n========== MANAGEMENT KPI SUMMARY ==========")

print(f"Total Transactions : {total_transactions}")
print(f"Returned Transactions: {returned_transactions}")
print(f"Net Sales          : {net_sales:.2f}")
print(f"Total Cost         : {total_cost:.2f}")
print(f"Gross Profit       : {gross_profit:.2f}")
print(f"Gross Margin       : {gross_margin:.2f}%")
print(f"Return Rate        : {return_rate:.2f}%")

# ------------------------------------------------
# 7. RECONCILIATION WITH TASK 02
# ------------------------------------------------

task02_baseline = {
    "Net Sales": 699180.00,
    "Gross Profit": 244662.88,
    "Gross Margin": 34.99,
    "Return Rate": 8.07
}

task03_results = {
    "Net Sales": net_sales,
    "Gross Profit": gross_profit,
    "Gross Margin": gross_margin,
    "Return Rate": return_rate
}

print("\n========== TASK 02 RECONCILIATION ==========")

reconciliation = []

for kpi, expected in task02_baseline.items():

    observed = task03_results[kpi]

    passed = np.isclose(
        expected,
        observed,
        atol=0.01
    )

    reconciliation.append({
        "KPI": kpi,
        "Task_02_Expected": expected,
        "Task_03_Observed": round(observed, 2),
        "Difference": round(observed - expected, 2),
        "Status": "PASS" if passed else "FAIL"
    })

    print(
        f"{kpi}: Expected={expected:.2f}, "
        f"Observed={observed:.2f}, "
        f"Status={'PASS' if passed else 'FAIL'}"
    )

# Save reconciliation report
reconciliation_df = pd.DataFrame(reconciliation)

reconciliation_df.to_csv(
    OUTPUT_DIR / "kpi_reconciliation.csv",
    index=False
)

if not (reconciliation_df["Status"] == "PASS").all():
    raise ValueError(
        "Task 02 reconciliation failed. Investigate differences."
    )

print("\nReconciliation report saved successfully.")
print("\nKPI ANALYSIS COMPLETED SUCCESSFULLY.")
