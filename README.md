# FinTech Payment Transaction Analysis

**End-to-end payment analytics project** covering data engineering, EDA, SQL, financial
analysis, fraud detection, and Power BI dashboarding — built on a 100,000+ row synthetic
dataset modeled on Indian digital payment behaviour (UPI, cards, wallets, net banking).

> Built as an MBA (Finance) portfolio project to demonstrate both finance domain knowledge and
> technical (Python/SQL/Power BI) execution for Financial Analyst, FinTech Analyst, Business
> Analyst, Data Analyst, Risk Analyst, and Corporate Finance Analyst roles.

---

## 1. Project Overview

This project simulates the analytics function of a digital payments company (in the spirit of
Razorpay, PhonePe, or a card network's internal analytics team). It takes a raw transaction
feed through the full lifecycle a real analytics/finance team would follow: data generation →
cleaning → exploratory analysis → SQL-based reporting → financial metrics → fraud detection →
an executive Power BI dashboard → business insights and recommendations.

## 2. Problem Statement

Digital payment platforms must simultaneously grow transaction volume and revenue, minimize
payment failures, control fraud losses, and protect customer experience — four objectives that
can pull against each other. This project builds the data foundation and analysis a company
would use to balance all four, rather than optimizing any single metric in isolation. See
[Documentation/01_Business_Problem_and_Objectives.md](Documentation/01_Business_Problem_and_Objectives.md)
for the full framing.

## 3. Objectives

1. Quantify transaction volume, value, and growth trends
2. Identify the payment modes, banks, and channels driving revenue
3. Measure and explain payment failure rates
4. Detect and quantify fraud exposure
5. Calculate customer value metrics (CLV, ARPU) and cashback ROI
6. Identify top/bottom-performing states, cities, and merchants
7. Deliver a self-service Power BI dashboard for non-technical stakeholders
8. Convert findings into prioritized, actionable business recommendations

## 4. Dataset

- **101,232 synthetic transactions**, Jan 1 – Dec 31, 2024, generated with realistic Indian
  banks, cities, merchants, seasonality, failure patterns, and fraud correlations (no real
  customer data — see [Python/01_generate_dataset.py](Python/01_generate_dataset.py)).
- 37 source columns spanning transaction, customer, merchant, device, and financial fields;
  grows to 47 columns after feature engineering in the cleaning step.
- Deliberately includes realistic data-quality issues (duplicates, missing values, inconsistent
  casing, negative/outlier amounts) that the cleaning script (Step 2) detects and fixes.

| File | Description |
|---|---|
| `Dataset/fintech_transactions_raw.csv` | Raw generated data, with intentional quality issues |
| `Dataset/fintech_transactions_clean.csv` | Cleaned + feature-engineered (analysis-ready) |
| `Dataset/fintech_transactions_fraud_flagged.csv` | Clean data + 7 fraud indicators + risk score |

## 5. Tools Used

Python (pandas, NumPy, Matplotlib, openpyxl) · SQL (PostgreSQL/MySQL) · Microsoft Excel ·
Power BI Desktop (DAX) · Git

## 6. Architecture / Workflow

```
Data Generation (Python)
        │
        ▼
Data Cleaning & Feature Engineering (Python)
        │
        ├──────────────► Exploratory Data Analysis (Python + matplotlib)
        │
        ├──────────────► SQL Layer (schema, lookup tables, 58 queries, views, stored procedure)
        │
        ├──────────────► Financial Analysis (Python → text report + Excel workbook)
        │
        ├──────────────► Fraud Detection (Python → 7-indicator rules engine + risk score)
        │
        └──────────────► Power BI Dashboard (star schema + DAX measures, 5 pages)
                                  │
                                  ▼
                  Business Insights → Recommendations → Report/Presentation
```

## 7. How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the pipeline in order
python Python/01_generate_dataset.py      # Dataset/fintech_transactions_raw.csv
python Python/02_data_cleaning.py         # Dataset/fintech_transactions_clean.csv
python Python/03_eda_analysis.py          # Documentation/EDA_Charts/*.png + summary report
python Python/04_financial_analysis.py    # Excel/FinTech_Financial_Analysis.xlsx + report
python Python/05_fraud_detection.py       # Dataset/..._fraud_flagged.csv + report
python Python/06_build_presentation.py    # presentation.pptx (15 slides, project root)
```

Each script is independently runnable and reads/writes only within `Dataset/`, `Documentation/`,
and `Excel/` — re-running the pipeline from scratch reproduces every downstream file.

**SQL**: load `SQL/01_schema.sql` → `SQL/03_lookup_tables.sql` → `SQL/02_load_data_notes.sql`
(load the CSV or use the bundled sample INSERTs) → run any query in `SQL/04_analysis_queries.sql`.

**Power BI**: follow [PowerBI/PowerBI_Dashboard_Guide.md](PowerBI/PowerBI_Dashboard_Guide.md) —
data model, every DAX measure, page-by-page layout, and theme — to rebuild the dashboard in
Power BI Desktop from `Dataset/fintech_transactions_clean.csv`.

## 8. Requirements

See [requirements.txt](requirements.txt) — `pandas`, `numpy`, `matplotlib`, `openpyxl`.
Python 3.10+ recommended.

## 9. SQL

`SQL/` contains a full relational layer: schema with constraints and indexes, two lookup/
dimension tables (`state_region`, `bank_type`) for JOIN demonstrations, sample data, and
**58 documented queries** covering `GROUP BY`/`ORDER BY`, `CASE WHEN`, `HAVING`, `INNER`/`LEFT`/
`RIGHT JOIN`, CTEs, window functions (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`/`LEAD`, `NTILE`),
subqueries (scalar, correlated, `IN`, `EXISTS`), views, and a stored procedure/function.

## 10. Python

`Python/` contains five modular, PEP 8-formatted, commented scripts — dataset generation,
cleaning, EDA, financial analysis, and fraud detection — each documented in its module
docstring with purpose, inputs, and outputs.

## 11. Power BI Dashboard

A 5-page executive dashboard (Overview, Revenue & Merchants, Customer Insights, Risk & Fraud,
Drill-through Detail) with cards, line/bar/donut/treemap/ribbon/waterfall/scatter charts, a map,
a matrix, slicers, bookmarks, drill-through, a tooltip page, Key Influencers, and a Decomposition
Tree — fully specified with DAX in
[PowerBI/PowerBI_Dashboard_Guide.md](PowerBI/PowerBI_Dashboard_Guide.md). Screenshots of the
built dashboard belong in `Dashboard Screenshots/`.

## 12. Business Insights

34 data-grounded insights (e.g., *"UPI carries 58.0% of transaction volume with the lowest
failure rate of any payment mode at 6.06%"*, *"the top 20% of customers generate 64.5% of
revenue"*) — see [Documentation/05_Business_Insights.md](Documentation/05_Business_Insights.md).

## 13. Future Scope

- Replace the rule-based fraud engine with a supervised ML model (e.g., gradient boosting)
  trained on the engineered fraud-indicator features.
- Extend the dataset to a multi-year horizon to analyze year-over-year (not just seasonal)
  trends.
- Add a real-time streaming layer (e.g., Kafka + a feature store) to simulate live transaction
  scoring rather than batch analysis.
- Connect Power BI via DirectQuery/live connection to a hosted SQL instance for a fully
  self-refreshing dashboard.

## 14. Folder Structure

```
MBA Project/
│
├── Dataset/
│   ├── fintech_transactions_raw.csv
│   ├── fintech_transactions_clean.csv
│   └── fintech_transactions_fraud_flagged.csv
├── SQL/
│   ├── 01_schema.sql
│   ├── 02_load_data_notes.sql
│   ├── 03_lookup_tables.sql
│   └── 04_analysis_queries.sql
├── Python/
│   ├── 01_generate_dataset.py
│   ├── 02_data_cleaning.py
│   ├── 03_eda_analysis.py
│   ├── 04_financial_analysis.py
│   ├── 05_fraud_detection.py
│   └── 06_build_presentation.py
├── PowerBI/
│   └── PowerBI_Dashboard_Guide.md
├── Excel/
│   └── FinTech_Financial_Analysis.xlsx
├── Dashboard Screenshots/
│   └── (Power BI .pbix screenshots go here)
├── Documentation/
│   ├── 01_Business_Problem_and_Objectives.md
│   ├── 02_EDA_Summary_Report.txt
│   ├── 03_Financial_Analysis_Report.txt
│   ├── 04_Fraud_Detection_Report.txt
│   ├── 05_Business_Insights.md
│   ├── 06_Recommendations.md
│   ├── 07_Resume_Section.md
│   ├── 08_Interview_Questions.md
│   ├── EDA_Charts/ (18 PNG visualizations)
│   └── Project_Report.md
├── README.md
├── requirements.txt
├── presentation.pptx (15 slides, generated by Python/06_build_presentation.py)
└── LICENSE
```

## 15. License

MIT License — see [LICENSE](LICENSE). This project uses entirely synthetic data; no real
customer, transaction, or institutional data is included.

---
*For the resume-ready project description and bullet points, see
[Documentation/07_Resume_Section.md](Documentation/07_Resume_Section.md). For interview
preparation, see [Documentation/08_Interview_Questions.md](Documentation/08_Interview_Questions.md).*
