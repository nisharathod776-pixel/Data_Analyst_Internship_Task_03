
from pathlib import Path
import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.formatting.rule import CellIsRule

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "retail-sales-cleaned.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

WORKBOOK_FILE = OUTPUT_DIR / "Management_KPI_Dashboard.xlsx"

# ==========================================
# 2. LOAD AND PREPARE DATA
# ==========================================

df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"], errors="coerce")

if df["date"].isna().any():
    raise ValueError("Invalid dates found.")

if not df["returned"].isin([0, 1]).all():
    raise ValueError("Invalid return indicator.")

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
# 3. CREATE WORKBOOK AND SHEETS
# ==========================================

wb = Workbook()

dashboard = wb.active
dashboard.title = "Management Dashboard"

transactions = wb.create_sheet("Transaction Details")
monthly_ws = wb.create_sheet("Monthly Analysis")
category_ws = wb.create_sheet("Category Analysis")
region_ws = wb.create_sheet("Region Analysis")
recon_ws = wb.create_sheet("Reconciliation")
validation_ws = wb.create_sheet("Validation")

# Recalculate formulas when opened in Excel
wb.calculation.fullCalcOnLoad = True
wb.calculation.forceFullCalc = True
wb.calculation.calcMode = "auto"

# ==========================================
# 4. COMMON STYLES
# ==========================================

navy = "17365D"
blue = "4472C4"
light_blue = "D9EAF7"
white = "FFFFFF"
green = "E2F0D9"
red = "FCE4D6"
grey = "E7E6E6"

header_fill = PatternFill("solid", fgColor=navy)
sub_fill = PatternFill("solid", fgColor=light_blue)

thin_border = Border(
    left=Side(style="thin", color="D9E1F2"),
    right=Side(style="thin", color="D9E1F2"),
    top=Side(style="thin", color="D9E1F2"),
    bottom=Side(style="thin", color="D9E1F2")
)

def style_header(ws, row, start_col, end_col):
    for col in range(start_col, end_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = header_fill
        cell.font = Font(color=white, bold=True)
        cell.alignment = Alignment(horizontal="center")
        cell.border = thin_border

def add_dataframe(ws, dataframe):
    for col_index, column in enumerate(dataframe.columns, 1):
        ws.cell(1, col_index, column)

    style_header(ws, 1, 1, len(dataframe.columns))

    for row_index, row in enumerate(
        dataframe.itertuples(index=False, name=None), 2
    ):
        for col_index, value in enumerate(row, 1):
            if pd.isna(value):
                value = None
            ws.cell(row_index, col_index, value)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    for column_cells in ws.columns:
        letter = column_cells[0].column_letter
        ws.column_dimensions[letter].width = min(
            max(len(str(c.value or "")) for c in column_cells) + 3,
            24
        )

# ==========================================
# 5. TRANSACTION DETAILS SHEET
# ==========================================

transaction_columns = [
    "order_id", "date", "month", "region", "category",
    "quantity", "unit_price", "unit_cost", "returned",
    "net_sales", "net_cost", "gross_profit"
]

transaction_data = df[transaction_columns].copy()
transaction_data["date"] = transaction_data["date"].dt.strftime("%Y-%m-%d")

add_dataframe(transactions, transaction_data)

# ==========================================
# 6. SUMMARY SHEETS
# ==========================================

monthly = pd.read_csv(OUTPUT_DIR / "monthly_analysis.csv")
category = pd.read_csv(OUTPUT_DIR / "category_analysis.csv")
region = pd.read_csv(OUTPUT_DIR / "region_analysis.csv")

add_dataframe(monthly_ws, monthly)
add_dataframe(category_ws, category)
add_dataframe(region_ws, region)

# ==========================================
# 7. RECONCILIATION SHEET
# ==========================================

recon_ws.append([
    "KPI", "Task 02 Expected", "Task 03 Observed", "Status"
])

baseline = {
    "Net Sales": 699180.00,
    "Gross Profit": 244662.88,
    "Gross Margin (%)": 34.99,
    "Return Rate (%)": 8.07
}

observed = {
    "Net Sales": df["net_sales"].sum(),
    "Gross Profit": df["gross_profit"].sum(),
    "Gross Margin (%)": (
        df["gross_profit"].sum() / df["net_sales"].sum() * 100
    ),
    "Return Rate (%)": df["returned"].mean() * 100
}

for kpi, expected in baseline.items():
    actual = observed[kpi]
    status = "PASS" if np.isclose(
        expected, actual, atol=0.01
    ) else "FAIL"

    recon_ws.append([kpi, expected, actual, status])

style_header(recon_ws, 1, 1, 4)
recon_ws.freeze_panes = "A2"

# ==========================================
# 8. VALIDATION SHEET
# ==========================================

validation_ws.append([
    "Test ID",
    "Test Case",
    "Expected Result",
    "Observed Result",
    "Status",
    "Evidence"
])

normal_pass = np.isclose(
    df["net_sales"].sum(), 699180.00, atol=0.01
)

# Test an impossible region selection
unknown_region_sales = df.loc[
    df["region"] == "Unknown", "net_sales"
].sum()

no_data_pass = np.isclose(unknown_region_sales, 0)

valid_regions = ["All"] + sorted(df["region"].unique().tolist())
invalid_region = "Unknown"
invalid_filter_rejected = invalid_region not in valid_regions

validation_rows = [
    [
        "TC01",
        "Normal dataset",
        "Net sales should equal 699180.00",
        f'{df["net_sales"].sum():.2f}',
        "PASS" if normal_pass else "FAIL",
        "Python KPI reconciliation"
    ],
    [
        "TC02",
        "No matching region",
        "No matching transactions; sales should be zero",
        f"{unknown_region_sales:.2f}",
        "PASS" if no_data_pass else "FAIL",
        "Python no-data test"
    ],
    [
        "TC03",
        "Invalid region filter",
        "Unknown region should be rejected",
        "Rejected by allowed-region check"
        if invalid_filter_rejected else "Accepted",
        "PASS" if invalid_filter_rejected else "FAIL",
        "Python filter validation"
    ]
]

for row in validation_rows:
    validation_ws.append(row)

style_header(validation_ws, 1, 1, 6)
validation_ws.freeze_panes = "A2"

for ws in [recon_ws, validation_ws]:
    for column_cells in ws.columns:
        letter = column_cells[0].column_letter
        ws.column_dimensions[letter].width = 25

print("Workbook foundation created successfully.")
print("Next: add the interactive dashboard and charts.")


# ==========================================
# 9. INTERACTIVE MANAGEMENT DASHBOARD
# ==========================================

dashboard.sheet_view.showGridLines = False

dashboard.merge_cells("A1:H2")
dashboard["A1"] = "RETAIL MANAGEMENT KPI DASHBOARD"
dashboard["A1"].font = Font(
    name="Arial", size=20, bold=True, color=white
)
dashboard["A1"].fill = header_fill
dashboard["A1"].alignment = Alignment(
    horizontal="center", vertical="center"
)

dashboard.row_dimensions[1].height = 30
dashboard.row_dimensions[2].height = 20

# ==========================================
# FILTERS
# ==========================================

dashboard["A4"] = "Region Filter"
dashboard["B4"] = "All"

dashboard["D4"] = "Month Filter"
dashboard["E4"] = "All"

for cell in ["A4", "D4"]:
    dashboard[cell].font = Font(bold=True, color=navy)

for cell in ["B4", "E4"]:
    dashboard[cell].fill = PatternFill("solid", fgColor=light_blue)
    dashboard[cell].font = Font(bold=True)
    dashboard[cell].alignment = Alignment(horizontal="center")
    dashboard[cell].border = thin_border

regions = ["All"] + sorted(df["region"].unique().tolist())
months = ["All"] + sorted(df["month"].unique().tolist())

# Dropdown source lists on a hidden helper sheet
lists_ws = wb.create_sheet("Filter Lists")

for index, value in enumerate(regions, 1):
    lists_ws.cell(index, 1, value)

for index, value in enumerate(months, 1):
    lists_ws.cell(index, 2, value)

lists_ws.sheet_state = "hidden"

# ==========================================
# CORRECT EXCEL DROPDOWN LISTS
# ==========================================

region_validation = DataValidation(
    type="list",
    formula1='"All,East,North,South,West"',
    allow_blank=False
)

month_validation = DataValidation(
    type="list",
    formula1='"All,2026-01,2026-02,2026-03,2026-04,2026-05"',
    allow_blank=False
)

dashboard.add_data_validation(region_validation)
dashboard.add_data_validation(month_validation)

region_validation.add(dashboard["B4"])
month_validation.add(dashboard["E4"])

# Default selections
dashboard["B4"] = "All"
dashboard["E4"] = "All"

# ==========================================
# KPI CARD LAYOUT
# ==========================================

cards = [
    ("A6:B6", "A7:B9", "NET SALES"),
    ("C6:D6", "C7:D9", "GROSS PROFIT"),
    ("E6:F6", "E7:F9", "GROSS MARGIN"),
    ("G6:H6", "G7:H9", "RETURN RATE")
]

for title_range, value_range, title in cards:
    dashboard.merge_cells(title_range)
    dashboard.merge_cells(value_range)

    title_cell = dashboard[title_range.split(":")[0]]
    value_cell = dashboard[value_range.split(":")[0]]

    title_cell.value = title
    title_cell.fill = header_fill
    title_cell.font = Font(bold=True, color=white, size=11)
    title_cell.alignment = Alignment(horizontal="center")

    value_cell.fill = PatternFill("solid", fgColor=light_blue)
    value_cell.font = Font(bold=True, color=navy, size=18)
    value_cell.alignment = Alignment(
        horizontal="center", vertical="center"
    )

    for row in dashboard[title_range]:
        for cell in row:
            cell.fill = header_fill

    for row in dashboard[value_range]:
        for cell in row:
            cell.fill = PatternFill("solid", fgColor=light_blue)
            cell.border = thin_border


# ==========================================
# FILTERED KPI FORMULAS - CORRECTED
# ==========================================

last_row = len(df) + 1

region_range = (
    f"'Transaction Details'!$D$2:$D${last_row}"
)
month_range = (
    f"'Transaction Details'!$C$2:$C${last_row}"
)
sales_range = (
    f"'Transaction Details'!$J$2:$J${last_row}"
)
profit_range = (
    f"'Transaction Details'!$L$2:$L${last_row}"
)
order_range = (
    f"'Transaction Details'!$A$2:$A${last_row}"
)
returned_range = (
    f"'Transaction Details'!$I$2:$I${last_row}"
)

def filtered_sum(sum_range):

    return (
        f'=IF($B$4="All",'
        f'IF($E$4="All",SUM({sum_range}),'
        f'SUMIFS({sum_range},{month_range},$E$4)),'
        f'IF($E$4="All",'
        f'SUMIFS({sum_range},{region_range},$B$4),'
        f'SUMIFS({sum_range},{region_range},$B$4,'
        f'{month_range},$E$4)))'
    )

def filtered_count():

    return (
        f'=IF($B$4="All",'
        f'IF($E$4="All",COUNTA({order_range}),'
        f'COUNTIFS({order_range},"<>",{month_range},$E$4)),'
        f'IF($E$4="All",'
        f'COUNTIFS({order_range},"<>",{region_range},$B$4),'
        f'COUNTIFS({order_range},"<>",{region_range},$B$4,'
        f'{month_range},$E$4)))'
    )

def filtered_returns():

    return (
        f'=IF($B$4="All",'
        f'IF($E$4="All",COUNTIF({returned_range},1),'
        f'COUNTIFS({returned_range},1,{month_range},$E$4)),'
        f'IF($E$4="All",'
        f'COUNTIFS({returned_range},1,{region_range},$B$4),'
        f'COUNTIFS({returned_range},1,{region_range},$B$4,'
        f'{month_range},$E$4)))'
    )

dashboard["A7"] = filtered_sum(sales_range)
dashboard["C7"] = filtered_sum(profit_range)

dashboard["E7"] = '=IFERROR(C7/A7*100,0)'

dashboard["G7"] = (
    f'=IFERROR(({filtered_returns()[1:]})/'
    f'({filtered_count()[1:]})*100,0)'
)

dashboard["A7"].number_format = '#,##0.00'
dashboard["C7"].number_format = '#,##0.00'
dashboard["E7"].number_format = '0.00"%"'
dashboard["G7"].number_format = '0.00"%"'

# ==========================================
# DATE RANGE
# ==========================================

dashboard.merge_cells("A11:H11")
dashboard["A11"] = (
    f'Data period: {df["date"].min():%d %b %Y} '
    f'to {df["date"].max():%d %b %Y}'
)

dashboard["A11"].font = Font(
    bold=True, color=navy, size=11
)
dashboard["A11"].alignment = Alignment(horizontal="center")

# ==========================================
# NO-DATA MESSAGE - CORRECTED
# ==========================================

dashboard.merge_cells("A13:H13")

dashboard["A13"] = (
    f'=IF(({filtered_count()[1:]})=0,'
    '"No data available for selected filters",'
    '"Dashboard updated successfully")'
)

dashboard["A13"].font = Font(
    italic=True, color=navy, size=10
)

dashboard["A13"].alignment = Alignment(
    horizontal="center"
)

# ==========================================
# DASHBOARD COLUMN WIDTHS
# ==========================================

for column in "ABCDEFGH":
    dashboard.column_dimensions[column].width = 17

dashboard.row_dimensions[7].height = 28
dashboard.freeze_panes = "A4"

print("Interactive filters and KPI cards added.")


# ==========================================
# 10. DYNAMIC CHART DATA
# ==========================================

chart_data = wb.create_sheet("Chart Data")

chart_data.append(["Month", "Net Sales", "Gross Profit"])

region_filter = "'Management Dashboard'!$B$4"
month_filter = "'Management Dashboard'!$E$4"

transaction_region = (
    f"'Transaction Details'!$D$2:$D${last_row}"
)
transaction_month = (
    f"'Transaction Details'!$C$2:$C${last_row}"
)
transaction_sales = (
    f"'Transaction Details'!$J$2:$J${last_row}"
)
transaction_profit = (
    f"'Transaction Details'!$L$2:$L${last_row}"
)

transaction_category = (
    f"'Transaction Details'!$E$2:$E${last_row}"
)

# Monthly chart data
for index, month_value in enumerate(months[1:], 2):
    chart_data.cell(index, 1, month_value)

    chart_data.cell(
        index, 2,
        f'=SUMIFS({transaction_sales},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},A{index},'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

    chart_data.cell(
        index, 3,
        f'=SUMIFS({transaction_profit},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},A{index},'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

# Category chart data
chart_data.cell(1, 5, "Category")
chart_data.cell(1, 6, "Net Sales")
chart_data.cell(1, 7, "Gross Profit")

for index, category_value in enumerate(sorted(df["category"].unique()), 2):
    chart_data.cell(index, 5, category_value)

    chart_data.cell(
        index, 6,
        f'=SUMIFS({transaction_sales},'
        f'{transaction_category},E{index},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

    chart_data.cell(
        index, 7,
        f'=SUMIFS({transaction_profit},'
        f'{transaction_category},E{index},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

# Regional chart data
chart_data.cell(1, 9, "Region")
chart_data.cell(1, 10, "Net Sales")
chart_data.cell(1, 11, "Gross Profit")

for index, region_value in enumerate(sorted(df["region"].unique()), 2):
    chart_data.cell(index, 9, region_value)

    chart_data.cell(
        index, 10,
        f'=SUMIFS({transaction_sales},'
        f'{transaction_region},I{index},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

    chart_data.cell(
        index, 11,
        f'=SUMIFS({transaction_profit},'
        f'{transaction_region},I{index},'
        f'{transaction_region},IF({region_filter}="All","*",{region_filter}),'
        f'{transaction_month},IF({month_filter}="All","*",{month_filter}))'
    )

# ==========================================
# 11. MONTHLY TREND LINE CHART
# ==========================================

monthly_chart = LineChart()
monthly_chart.title = "Monthly Sales and Profit Trend"
monthly_chart.style = 13
monthly_chart.y_axis.title = "Currency Units"
monthly_chart.x_axis.title = "Month"
monthly_chart.height = 8
monthly_chart.width = 16

monthly_data = Reference(
    chart_data,
    min_col=2,
    max_col=3,
    min_row=1,
    max_row=len(months)
)

monthly_categories = Reference(
    chart_data,
    min_col=1,
    min_row=2,
    max_row=len(months)
)

monthly_chart.add_data(
    monthly_data,
    titles_from_data=True
)
monthly_chart.set_categories(monthly_categories)

dashboard.add_chart(monthly_chart, "A15")

# ==========================================
# 12. CATEGORY PROFITABILITY CHART
# ==========================================

category_chart = BarChart()
category_chart.type = "col"
category_chart.style = 10
category_chart.title = "Category Profitability Comparison"
category_chart.y_axis.title = "Currency Units"
category_chart.x_axis.title = "Category"
category_chart.height = 8
category_chart.width = 16

category_data = Reference(
    chart_data,
    min_col=6,
    max_col=7,
    min_row=1,
    max_row=len(df["category"].unique()) + 1
)

category_categories = Reference(
    chart_data,
    min_col=5,
    min_row=2,
    max_row=len(df["category"].unique()) + 1
)

category_chart.add_data(
    category_data,
    titles_from_data=True
)
category_chart.set_categories(category_categories)

dashboard.add_chart(category_chart, "I15")

# ==========================================
# 13. REGIONAL PERFORMANCE CHART
# ==========================================

region_chart = BarChart()
region_chart.type = "bar"
region_chart.style = 12
region_chart.title = "Regional Performance Comparison"
region_chart.x_axis.title = "Currency Units"
region_chart.y_axis.title = "Region"
region_chart.height = 8
region_chart.width = 16

region_data = Reference(
    chart_data,
    min_col=10,
    max_col=11,
    min_row=1,
    max_row=len(df["region"].unique()) + 1
)

region_categories = Reference(
    chart_data,
    min_col=9,
    min_row=2,
    max_row=len(df["region"].unique()) + 1
)

region_chart.add_data(
    region_data,
    titles_from_data=True
)
region_chart.set_categories(region_categories)

dashboard.add_chart(region_chart, "A32")

# ==========================================
# 14. FINAL WORKBOOK FORMATTING
# ==========================================

chart_data.sheet_state = "hidden"

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False

# Highlight PASS / FAIL results
for ws in [recon_ws, validation_ws]:
    status_column = 4 if ws == recon_ws else 5

    ws.conditional_formatting.add(
        f"{ws.cell(2, status_column).coordinate}:"
        f"{ws.cell(ws.max_row, status_column).coordinate}",
        CellIsRule(
            operator="equal",
            formula=['"PASS"'],
            fill=PatternFill("solid", fgColor=green)
        )
    )

    ws.conditional_formatting.add(
        f"{ws.cell(2, status_column).coordinate}:"
        f"{ws.cell(ws.max_row, status_column).coordinate}",
        CellIsRule(
            operator="equal",
            formula=['"FAIL"'],
            fill=PatternFill("solid", fgColor=red)
        )
    )

# ==========================================
# 15. SAVE FINAL WORKBOOK
# ==========================================

wb.save(WORKBOOK_FILE)

print("Interactive filters and KPI cards added.")
print("Three dashboard charts added.")
print("Reconciliation and validation sheets added.")
print(f"Workbook saved: {WORKBOOK_FILE}")
