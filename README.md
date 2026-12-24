# Retail Sales Management KPI Dashboard

## Project Overview

This project focuses on analyzing retail sales performance and building an interactive Management KPI Dashboard using Python, Pandas, and Streamlit.

The dashboard helps users monitor key business performance indicators, analyze monthly sales trends, compare category profitability, and evaluate regional performance.

## Technologies Used

- Python
- Pandas
- Streamlit
- CSV Data
- Data Visualization

## Key Features

- Interactive Region and Month filters
- Net Sales KPI
- Gross Profit KPI
- Gross Margin KPI
- Return Rate KPI
- Monthly Sales Trend
- Category Profitability Comparison
- Regional Performance Analysis
- Transaction Details
- Filtered Data CSV Download

## Key Business Metrics

| Metric | Result |
|---|---:|
| Total Transactions | 483 |
| Returned Transactions | 39 |
| Net Sales | 699,180.00 |
| Total Cost | 454,517.12 |
| Gross Profit | 244,662.88 |
| Gross Margin | 34.99% |
| Return Rate | 8.07% |

*Note: Currency is not specified in the supplied dataset, so values are presented in currency units.*

## Project Structure

```text
Data_Analyst_Internship_Task_03/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── documentation/
├── evidence/
├── output/
├── scripts/
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Data Analysis and Validation

The project includes:
- Dataset inspection
- KPI calculations
- Task 02 KPI reconciliation
- Monthly sales analysis
- Category profitability analysis
- Regional performance analysis
- Validation checks

The calculated Net Sales and Gross Profit totals were successfully reconciled with the previous task's results.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Data_Analyst_Internship_Task_03
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Dashboard

```bash
python -m streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## Assumptions and Limitations

- The project uses the supplied simulated retail dataset.
- Currency units are not specified in the source data.
- Analysis is based on the available transaction records.
- Dashboard results depend on the selected filters and available data.

## Project Objective

The objective is to transform cleaned retail transaction data into meaningful business insights through KPI analysis and an interactive dashboard.

## Author

Data Analyst Internship – Task 03

## 🚀 Live Project

**Live Dashboard:**  
https://dataanalystinternshiptask03-od9hzvmcenbbuxmdnhg42a.streamlit.app/

**GitHub Repository:**  
https://github.com/nisharathod776-pixel/Data_Analyst_Internship_Task_03

The interactive dashboard allows users to explore retail sales performance through KPI cards, monthly sales trends, category profitability, regional performance, filters, and transaction-level data.