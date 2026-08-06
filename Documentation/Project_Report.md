# FinTech Payment Transaction Analysis
## A Project Report

**Submitted as part of an MBA (Finance) portfolio | Domain: Digital Payments / FinTech Analytics**

**Author**: Shaik Nawaz
**Tools**: Python, SQL, Microsoft Excel, Microsoft Power BI
**Analysis Period**: January 1, 2024 – December 31, 2024
**Dataset Size**: 101,232 synthetic transactions

---

## Table of Contents

1. Abstract
2. Introduction
3. Literature Review
4. Objectives
5. Methodology
6. Dataset
7. Data Cleaning
8. Exploratory Data Analysis
9. SQL Analysis
10. Power BI Dashboard
11. Financial Analysis
12. Fraud Detection
13. Business Insights
14. Recommendations
15. Conclusion
16. Future Work
17. References

---

## 1. Abstract

Digital payments have become the dominant mode of consumer and merchant transactions in India,
driven by the Unified Payments Interface (UPI), widespread smartphone penetration, and an
increasingly cashless retail economy. For any FinTech company, bank, or payment aggregator
operating in this space, transaction-level data is simultaneously a finance asset (it drives
revenue), a risk asset (it carries fraud exposure), and a behavioural asset (it reveals customer
preferences). This report documents an end-to-end analytics project built on a 101,232-row
synthetic dataset of Indian digital payment transactions, covering the full analytics lifecycle:
data generation, cleaning, exploratory data analysis, SQL-based reporting, financial metric
calculation, rule-based fraud detection, and an executive Power BI dashboard.

The analysis finds that UPI accounts for 58.0% of transaction volume with the lowest failure
rate (6.06%) of any payment mode, while Net Banking has the highest failure rate (13.42%) despite
carrying meaningful volume. Fraud is concentrated in Web-channel, night-hour, and cross-state
transactions; a 7-indicator rules engine achieves an 11.5% confirmed-fraud density in its
highest-risk tier versus a 1.16% population baseline — roughly a 10x lift. Revenue is highly
concentrated: the top 20% of customers generate 64.5% of total transaction value, a textbook
Pareto pattern. The report closes with 34 business insights and 26 prioritized recommendations
spanning fraud reduction, revenue growth, retention, and payment infrastructure, along with the
complete technical deliverables (Python scripts, SQL query library, Power BI design
specification, and Excel workbook) needed to reproduce and extend the analysis.

---

## 2. Introduction

India's digital payments ecosystem has grown from a card- and net-banking-dominated system into
one overwhelmingly driven by UPI, which alone processes tens of billions of transactions monthly
across the National Payments Corporation of India's (NPCI) rails. This shift has created both
enormous opportunity and enormous analytical complexity for the companies operating in this
space — payment aggregators, wallets, banks, and card networks all need to answer the same core
questions from the same kind of raw material: a table of transactions with a timestamp, an
amount, a status, and a set of dimensions describing who transacted, how, and where.

This project treats that raw material as a case study. Rather than analyzing a single metric in
isolation, it deliberately builds a *multi-dimensional* view of transaction data — finance
(revenue, growth, unit economics), risk (fraud, failure), and customer behaviour (segmentation,
retention) — because in practice these three views constantly interact. A change that improves
one (e.g., loosening fraud rules to raise approval rates) can directly damage another. The goal
of this report is to demonstrate the analytical workflow, tooling, and business judgment needed
to work across all three simultaneously — the exact skill set expected of a Financial Analyst,
Business Analyst, Data Analyst, or Risk Analyst working in FinTech, banking, or payments
advisory (e.g., at a Big Four firm serving payments clients).

### 2.1 Why Synthetic Data

Real transaction-level payment data is subject to strict privacy and regulatory constraints
(RBI data-localization rules, PCI-DSS, and basic customer-privacy obligations) that make it
impossible to publish or share in a public portfolio project. This project instead uses a
carefully engineered **synthetic** dataset: real Indian bank names, cities, and merchant brands
are used for realism, and the data-generation process deliberately encodes real-world patterns
— weekend and festive-season seasonality, payment-mode-specific failure rates, and fraud
correlated with night-hour/high-value/cross-state/new-customer conditions — so that the
downstream analysis is methodologically identical to what would be done on real data, without
any privacy risk. Section 6 documents the generation process in full.

---

## 3. Literature Review

This project draws on established practice from three overlapping fields:

**Payments industry practice.** Payment aggregators and networks (Razorpay, PhonePe, Visa,
Mastercard) publish engineering and product blogs describing internal "payments health"
dashboards that track authorization/success rate, latency, and failure-reason breakdowns by
bank/PSP in near real time — precisely the kind of view built in this project's Power BI
dashboard (Section 10) and SQL views (Section 9).

**Fraud analytics literature.** Rule-based fraud detection — flagging transactions based on
velocity, geographic mismatch, and time-of-day anomalies — is the standard first layer of
production fraud systems before a supervised machine-learning model is introduced, precisely
because rules are transparent and auditable in a way black-box models are not (a requirement
under most banking/payments regulatory regimes, including RBI's expectations around explainable
risk controls). This project's Section 12 rules engine follows that same design pattern.

**Financial analytics / unit economics.** Metrics like Customer Lifetime Value (CLV), Average
Revenue Per Customer (ARPU), and Return on Investment for a specific spend category (here,
cashback) are standard tools from SaaS and consumer-fintech unit-economics analysis, adapted in
Section 11 to a transaction-volume business rather than a subscription business.

---

## 4. Objectives

The project is structured around ten objectives, each mapped to a specific deliverable:

1. Quantify total transaction volume, value, and growth trend (Sections 8, 11)
2. Identify the payment modes, banks, and channels driving revenue (Sections 8, 9)
3. Measure and explain the transaction failure rate (Sections 8, 12)
4. Detect and quantify fraud exposure (Section 12)
5. Understand customer segments and their value — CLV, ARPU (Section 11)
6. Evaluate cashback/reward ROI (Section 11)
7. Identify top/bottom performing states, cities, and merchants (Sections 8, 9)
8. Provide a self-service Power BI dashboard for non-technical stakeholders (Section 10)
9. Convert findings into prioritized business recommendations (Section 14)
10. Demonstrate an end-to-end, production-quality analytics workflow (all sections)

---

## 5. Methodology

The project follows an eight-stage pipeline, with each stage implemented as an independently
runnable, documented Python script (or SQL/Power BI artifact):

```
1. Data Generation        Python/01_generate_dataset.py
2. Data Cleaning          Python/02_data_cleaning.py
3. Exploratory Analysis   Python/03_eda_analysis.py
4. SQL Analysis           SQL/01-04_*.sql
5. Financial Analysis     Python/04_financial_analysis.py
6. Fraud Detection        Python/05_fraud_detection.py
7. Power BI Dashboard     PowerBI/PowerBI_Dashboard_Guide.md
8. Insights & Reporting   Documentation/05-08_*.md, presentation.pptx
```

Every downstream artifact (chart, SQL result, Excel workbook, Power BI measure, insight) traces
back to the single cleaned dataset produced in Stage 2, ensuring one consistent source of truth
across every deliverable — a deliberate design choice mirroring how a real analytics team avoids
"metric drift" between Finance's numbers and Product's numbers.

---

## 6. Dataset

### 6.1 Generation Approach

`Python/01_generate_dataset.py` builds the dataset using vectorized NumPy/pandas operations
(not row-by-row loops) across the following stages:

1. **Customer master** — 28,000 synthetic customers with demographic attributes (age, gender,
   occupation, income group, city/state, bank, card type, customer segment, credit limit),
   sampled from realistic weighted distributions (e.g., banks weighted toward SBI/HDFC/ICICI
   market share; cities weighted toward Mumbai/Delhi/Bengaluru).
2. **Transaction sampling** — 101,232 transactions sampled against customers using a
   Pareto-weighted distribution, so some customers transact far more often than others (this is
   what produces the Pareto revenue concentration documented in Section 8.9 and Section 13).
3. **Temporal fields** — dates sampled with weekend, festive-season (Oct-Nov), and month-end
   weighting; times sampled with a realistic lunch/evening peak distribution.
4. **Transaction attributes** — payment mode, device, OS, network, channel, merchant/category,
   and amount (category-specific log-normal distribution) generated with realistic weights.
5. **Status & failure** — an 8-9% failure rate is applied, weighted by payment mode (Net Banking
   and Wallet fail more often than UPI), with a realistic set of bank-side failure reasons.
6. **Fraud correlation** — a fraud probability model correlates fraud with high transaction
   value, night-hour timing, new-customer segment, Web channel, and cross-state merchant
   location — the same dimensions the Section 12 detection engine later re-derives independently.
7. **Cashback & rewards** — mode-specific cashback rates applied only to successful transactions.
8. **Deliberate data-quality issues** — missing values, duplicate rows, inconsistent text
   casing, negative amounts, and extreme outliers are intentionally injected so that Section 7's
   cleaning process has real problems to solve (rather than cleaning already-perfect data).
9. **Velocity fraud bursts** — 300 explicit "rapid transaction" clusters are injected (a
   customer transacting 4-6 times within the same hour) since fully independent random
   timestamps essentially never collide by chance across 101K rows — without this, the
   Section 12 "rapid transactions" fraud indicator would have nothing to detect.

### 6.2 Schema

| Column | Description |
|---|---|
| Transaction_ID | Unique transaction identifier |
| Transaction_Date, Transaction_Time | When the transaction occurred |
| Customer_ID, Age, Gender, Occupation, Income_Group | Customer demographics |
| City, State | Customer's registered location |
| Bank_Name, Payment_Mode, Card_Type | Payment instrument details |
| Merchant, Merchant_Category, Merchant_City, Merchant_State | Merchant details |
| Transaction_Amount, Transaction_Status, Failure_Reason | Core transaction outcome |
| Device_Type, Operating_System, Network_Type, Transaction_Channel | Technical context |
| Latitude, Longitude | Approximate geographic coordinates (for mapping) |
| Fraud_Flag | Ground-truth fraud label |
| Cashback, Reward_Points | Incentive fields |
| Credit_Limit, Remaining_Limit | Credit-card-specific fields |
| Customer_Segment | Premium / Regular / New / Dormant-Reactivated |
| Transaction_Duration | Processing time in seconds |
| Weekday, Month, Quarter, Year | Calendar attributes |

---

## 7. Data Cleaning

`Python/02_data_cleaning.py` implements an eight-step cleaning pipeline:

1. **Duplicate removal** — exact duplicate rows and duplicate Transaction_IDs are dropped
   (300 rows removed from the 101,532-row raw file).
2. **Text standardization** — whitespace trimmed and casing normalized across all categorical
   columns. A specific bug was found and fixed during this project: an initial case-normalization
   rule for Payment_Mode incorrectly treated "upi" (lowercase, injected as a data-quality issue)
   differently from "UPI", producing two separate categories in downstream aggregation. The fix
   — matching case-insensitively before re-casing — was verified by re-running the full
   downstream pipeline and confirming `Payment_Mode.value_counts()` showed exactly five clean
   categories.
3. **Invalid-value correction** — negative transaction amounts (data-entry glitches) are
   corrected via absolute value; zero-amount transactions are dropped as invalid; Age is clipped
   to a realistic 18-90 band.
4. **Missing-value treatment** — column-appropriate strategies are used rather than one blanket
   rule: Failure_Reason nulls are filled with "Not Applicable" (they are legitimately blank for
   successful transactions); Age is imputed with the median *within the same Occupation group*;
   Occupation uses the mode; Cashback nulls are filled with zero; Remaining_Limit is deliberately
   left null for non-credit-card transactions, since null is the *correct* value there, not
   missing data.
5. **Outlier treatment** — Transaction_Amount outliers are capped using the IQR method computed
   *per merchant category* (a ₹50,000 Electronics purchase is normal; a ₹50,000 Food & Dining
   purchase is not), using a conservative 3×IQR bound to preserve legitimate high-value
   transactions while controlling extreme data-entry-style outliers.
6. **Datetime conversion** — Transaction_Date and Transaction_Time are converted to proper
   datetime dtypes and combined into a single Transaction_DateTime field.
7. **Feature engineering** — nine new analysis-ready columns are added: Transaction_Hour,
   Time_of_Day (Morning/Afternoon/Evening/Night), Is_Weekend, Age_Group, Amount_Tier,
   Is_Domestic_Merchant, Credit_Utilization_Pct, Net_Value, and Is_High_Risk_Hour.
8. **Final validation** — automated assertions confirm Transaction_ID uniqueness, positive
   transaction amounts, and zero missing dates before the cleaned file is written.

The cleaning script reduces the raw 101,532-row file to a validated 101,232-row, 47-column
analysis-ready dataset (`Dataset/fintech_transactions_clean.csv`).

---

## 8. Exploratory Data Analysis

`Python/03_eda_analysis.py` answers the full set of EDA questions specified for this project,
producing 18 matplotlib visualizations (`Documentation/EDA_Charts/`) and a text summary report
(`Documentation/02_EDA_Summary_Report.txt`). Key findings by theme:

### 8.1 Volume & Central Tendency
- 101,232 total transactions; ₹20.69 crore total successful transaction value
- Average transaction value: ₹2,237.16; median: ₹1,328.34 (right-skewed distribution, as
  expected for transaction amounts)

### 8.2 Payment Mode
- UPI: 58.0% of volume, 6.06% failure rate (best reliability)
- Debit Card 15.0%, Credit Card 13.0%, Net Banking 8.1% (13.42% failure rate — worst
  reliability), Wallet 5.9%

### 8.3 Geography
- Maharashtra leads with ₹3.69 crore (17.8% of national volume); Karnataka and Delhi follow
- Assam, Jharkhand, and Odisha are the lowest-revenue states, roughly 8x below the top-5 average

### 8.4 Merchants
- Electronics is the top revenue category (₹3.87 crore); Croma, Apple Store India, and Samsung
  Store are the top 3 individual merchants

### 8.5 Time Trends
- 7 PM is the single busiest hour (8,664 transactions)
- Weekend volume is +34.9% above weekday average (driven by transaction count, not ticket size)
- Q4 revenue (₹6.87 crore) is 46% above Q1; October/November volume is 55-60% above the
  Jan-Sep monthly average — the year's clearest seasonality signal

### 8.6 Demographics
- Average transaction value is remarkably flat across age groups (₹2,211-₹2,250)
- Male customers contribute 52.2% of revenue vs. 45.8% for Female customers — a real but modest
  gap

### 8.7 Device & Technology
- Mobile: 71.7% of transactions; Android: 59.7% (roughly 3:1 over iOS)

### 8.8 Banking
- State Bank of India is the single largest bank by transaction value (₹4.16 crore)
- Private-sector banks collectively out-transact public-sector banks 54:46

### 8.9 Customer Concentration
- 21,875 unique paying customers
- Top 20% of customers generate 64.5% of total revenue — a clear Pareto pattern that directly
  informs the retention-focused recommendations in Section 14

Full charts and the complete numeric summary are available in
`Documentation/EDA_Charts/` and `Documentation/02_EDA_Summary_Report.txt`.

---

## 9. SQL Analysis

The `SQL/` directory implements a full relational analytics layer independent of the Python
pipeline, designed to demonstrate SQL proficiency against the same underlying data:

- **`01_schema.sql`** — DDL for the `transactions` fact table with column constraints
  (`CHECK` constraints on age, amount, status, fraud flag) and eight indexes chosen to match
  the query patterns used throughout the query library (date, customer, payment mode, merchant,
  state, status, fraud flag, bank, and a composite date+status index for the most common filter
  combination).
- **`02_load_data_notes.sql`** — a staging-table load pattern for the full cleaned CSV, plus
  seven hand-crafted sample rows so the schema and queries are runnable end-to-end without
  requiring the full dataset to be loaded first.
- **`03_lookup_tables.sql`** — two dimension tables (`state_region`, mapping states to
  geographic zones; `bank_type`, classifying banks as Public/Private) used to demonstrate
  realistic JOIN patterns against the fact table.
- **`04_analysis_queries.sql`** — **58 documented queries**, organized into 11 sections
  covering every required SQL concept:
  - `GROUP BY` / `ORDER BY` — 8 queries (volume, payment mode, state, merchant, monthly trend,
    demographic cross-tabs, bank market share, device/OS combinations)
  - `CASE WHEN` — 5 queries (amount tiering, time-of-day bucketing, risk labeling, weekend/
    weekday classification, credit-utilization banding)
  - `HAVING` — 5 queries (high-revenue merchants, above-average-failure states, high-fraud
    payment modes, power-user customers, high-ticket categories)
  - `INNER` / `LEFT` / `RIGHT JOIN` — 8 queries (region and bank-ownership performance,
    dimension-table gap detection)
  - CTEs — 6 queries (MoM growth, top customer per state, fraud-vs-lifetime-average, cashback
    ROI by mode, new-vs-returning revenue, high-value-customer payment mix)
  - Window functions — 9 queries (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, running totals, 7-day
    moving average, `LAG`/`LEAD`, `NTILE` quartiles, `PARTITION BY` share-of-total,
    `FIRST_VALUE`)
  - Subqueries — 5 queries (scalar, correlated, `IN`, `EXISTS`, `NOT EXISTS`)
  - Views — 3 queries (`vw_successful_transactions`, `vw_monthly_kpis`, `vw_fraud_watchlist`)
  - Index usage demonstration — 1 query (`EXPLAIN ANALYZE`)
  - Stored procedure/function — 1 (`sp_monthly_summary`, PostgreSQL function with a MySQL
    equivalent documented in comments)
  - Additional business/fraud queries — 7 bonus queries (velocity fraud detection, CLV ranking,
    ARPU by segment, merchant category risk matrix, cumulative fraud exposure)

Every query carries a one-line business-purpose comment explaining *why* a BI analyst or finance
team member would run it, not just what it technically does.

---

## 10. Power BI Dashboard

The dashboard design (fully specified in `PowerBI/PowerBI_Dashboard_Guide.md`) uses a star
schema (`Fact_Transactions` plus `Dim_Date`, `Dim_Customer`, `Dim_Merchant`, `Dim_Bank`) and
25+ DAX measures across five categories: core volume/revenue, success/failure/fraud rates,
cashback/rewards, growth/time-intelligence, and finance measures (CLV, ARPU, Return on
Cashback, Risk Score).

**Pages**:
1. **Executive Overview** — KPI cards, monthly trend line, payment-mode donut, transaction-
   status stacked column, state map, top-of-page slicers
2. **Revenue & Merchant Performance** — category/merchant treemap, top-merchant bar chart,
   payment-mode-share ribbon chart, bank×mode matrix, value-vs-risk scatter plot
3. **Customer Insights** — segment/demographic breakdowns, a Decomposition Tree for
   self-service revenue exploration, and a Key Influencers visual analyzing fraud drivers
4. **Risk & Fraud** — fraud/failure KPI cards, a waterfall bridging Total → Failed → Fraud →
   Net Clean transactions, failure-reason × payment-mode matrix, fraud watchlist table
5. **Drill-through Detail** — a customer/merchant-level detail page reached by right-click
   drill-through from any of the first four pages

The design also specifies a custom tooltip page, three bookmarks (age/income toggle, default
reset, fraud-focus filter), and a validated, accessibility-conscious color theme consistent
with the Python matplotlib charts so the two mediums read as one coherent visual system.

---

## 11. Financial Analysis

`Python/04_financial_analysis.py` computes the finance-specific metrics for the project,
writing both a text explanation report and a multi-sheet Excel workbook
(`Excel/FinTech_Financial_Analysis.xlsx`) with embedded charts for non-technical consumption.

| Metric | Formula | Result |
|---|---|---|
| Total Revenue (Success) | Σ Transaction_Amount where Status = Success | ₹20.69 crore |
| Average / Median Transaction Value | mean / median of Transaction_Amount | ₹2,237 / ₹1,328 |
| Customer Lifetime Value (CLV) | Historical realized revenue per customer | ₹9,459 average |
| ARPU | Total Revenue ÷ Distinct Customers | ₹9,459 |
| Success / Failure Ratio | Count of status ÷ Total transactions | 91.37% / 7.47% |
| Composite Risk Score (0-100) | 0.7 × Fraud Rate + 0.3 × Failure Rate, rescaled | 3.05 |
| Total Fraud Exposure | Σ Transaction_Amount where Fraud_Flag = Yes | ₹26,12,956 |
| Return on Cashback | (Revenue − Cashback Cost) ÷ Cashback Cost | ~177x |
| Customer Profitability | Total Spend − Total Cashback, per customer | ₹9,406 avg net |

The Risk Score formula intentionally weights fraud more heavily than failure (70:30) because
confirmed fraud is a direct, unrecoverable financial loss, while failures are largely an
operational/customer-experience cost — a common weighting pattern in vendor risk-scoring
models. The Return on Cashback figure (~177x) is the single most commercially interesting
number in this section: it indicates the platform is running a very lean incentive budget
(0.56% of revenue) relative to the revenue it appears to support, suggesting real headroom to
test a larger, more targeted cashback investment (see Recommendation 10 in Section 14).

---

## 12. Fraud Detection

`Python/05_fraud_detection.py` implements a transparent, rule-based fraud detection layer —
deliberately chosen over a black-box ML model as the appropriate first-pass control for a
project of this scope, since rules are auditable and explainable to a compliance/risk
stakeholder in a way a trained classifier is not (see Section 3, Literature Review).

**Seven fraud indicators**, each independently validated against its own threshold:

1. **Multiple failed transactions** — ≥3 failures for the same customer on the same day
   (card-testing / credential-stuffing signal)
2. **High-value transactions** — above the 95th percentile (₹7,210)
3. **Location mismatch** — customer state ≠ merchant state (10.3% of transactions — account-
   takeover / stolen-card signal, especially combined with other flags)
4. **Night transactions** — 12:00 AM-4:59 AM (1,975 transactions flagged)
5. **Rapid transactions (velocity)** — ≥4 transactions by the same customer within the same
   hour (1,532 transactions across 300 velocity clusters)
6. **Multiple devices** — customer used >3 distinct device types (27,889 transactions across
   1,142 customers)
7. **High cashback abuse** — cashback-to-amount ratio above the 99th percentile (925
   transactions)

Each transaction receives a **Fraud_Risk_Score** (0-7, count of triggered indicators) and a
**Fraud_Risk_Level** (Clean / Low / Medium / High-Critical), with thresholds calibrated against
the observed score distribution so the High/Critical band remains a small, genuinely-elevated
review queue (375 transactions, 0.37% of the dataset) rather than an empty or oversized bucket.

**Validation**: transactions in the High/Critical tier show an **11.5% confirmed-fraud rate**
(against the dataset's ground-truth Fraud_Flag) versus a **1.16%** population baseline — a
~10x concentration lift that validates the indicator design before any of these rules would be
promoted to an automated blocking action in a real system.

Eight fraud-prevention recommendations follow directly from this analysis (step-up
authentication, velocity limiting, geo-fencing alerts, night-hour risk multipliers, device
fingerprinting, cashback-abuse controls, failed-transaction lockout, and feeding these same
seven flags into a future supervised ML model) — detailed in full in
`Documentation/04_Fraud_Detection_Report.txt`.

---

## 13. Business Insights

Thirty-four insights were derived directly from the cleaned dataset (full list in
`Documentation/05_Business_Insights.md`), spanning reliability (UPI's 6.06% failure rate vs.
Net Banking's 13.42%), geography (Maharashtra's 17.8% national share vs. an 8x gap to the
weakest states), seasonality (Q4's 46% revenue premium over Q1), customer concentration (top
20% of customers = 64.5% of revenue), and risk (Web-channel and night-hour transactions
carrying 30-60% higher relative fraud rates than baseline). Each insight is written with the
specific number, its business meaning, and why it matters — the standard format used in
management-consulting-style reporting (McKinsey, Deloitte, EY, KPMG, PwC) so findings translate
directly into an executive-ready narrative rather than requiring further interpretation.

---

## 14. Recommendations

Twenty-six recommendations were developed across eight business objectives — reduce fraud,
increase revenue, improve retention, increase payment success, improve customer experience,
optimize cashback, increase merchant onboarding, and improve payment infrastructure — each
explicitly tied back to the specific insight(s) that motivate it (full list in
`Documentation/06_Recommendations.md`). The three highest-priority recommendations, selected by
an impact-versus-feasibility lens:

1. **Fix Net Banking's 13.42% failure rate** — the clearest, most measurable, engineering-
   addressable lever on the platform-wide 91.37% success rate.
2. **Add step-up authentication specifically on Web-channel checkouts** — the channel carries
   the highest fraud rate (1.46%) in the dataset.
3. **Build a tiered loyalty program anchored on the ₹74,804 top-1% CLV threshold** — protecting
   the customer cohort that already drives 64.5% of revenue has a higher expected return than
   broad-based new-customer acquisition spend.

---

## 15. Conclusion

This project demonstrates that a single, well-governed transaction dataset can support finance,
risk, and product decision-making simultaneously, provided the underlying data pipeline is
disciplined about cleaning, feature engineering, and consistent metric definitions across every
downstream tool (Python, SQL, Excel, Power BI). The headline findings — UPI's dominance and
reliability advantage, Net Banking's reliability gap, Web-channel fraud concentration, and
extreme customer-value concentration — are each independently actionable, and together they
form a coherent narrative: the platform's growth engine (UPI, festive seasonality, high-value
customers) and its two biggest operational risks (Net Banking failures, Web-channel fraud) are
cleanly separable, meaning the recommended fixes in Section 14 can be pursued without trading
off against each other.

## 16. Future Work

- **Machine learning fraud scoring**: train a supervised classifier (e.g., gradient boosting)
  on the seven engineered fraud-indicator features plus raw transaction attributes, using the
  rules-engine output in this report as the baseline to beat.
- **Multi-year analysis**: extend the synthetic dataset to a multi-year horizon to separate true
  year-over-year growth from single-year seasonal noise.
- **Real-time scoring**: simulate a streaming architecture (e.g., a message queue plus a feature
  store) to move from the batch analysis in this report to live, pre-authorization transaction
  scoring.
- **Live Power BI refresh**: connect the Power BI model via DirectQuery to a hosted SQL instance
  so the dashboard reflects new transactions without a manual data refresh.
- **Incrementality testing**: validate the Return on Cashback finding (Section 11) with a proper
  controlled experiment before acting on Recommendation 10, since the current ~177x figure is
  correlational, not causal.

## 17. References

1. National Payments Corporation of India (NPCI) — UPI product and volume documentation.
2. Reserve Bank of India (RBI) — Digital Payments and Fraud Risk Management guidelines.
3. Microsoft — Power BI DAX function reference documentation.
4. PostgreSQL Global Development Group — PostgreSQL 13+ SQL documentation (window functions,
   CTEs, PL/pgSQL).
5. Pandas Development Team — pandas documentation (data cleaning, feature engineering).
6. Industry practice references (public engineering/product blog posts): Razorpay, PhonePe, and
   card-network payments-reliability dashboard patterns, used as the design basis for Section 10.

---
*This report should be read alongside the full technical deliverables in the project
repository: `Python/`, `SQL/`, `PowerBI/`, `Excel/`, and `Documentation/`. See
[README.md](../README.md) for the complete folder structure and run instructions.*
