# Power BI Dashboard — Design & Build Guide

FinTech Payment Transaction Analysis | Source: `Dataset/fintech_transactions_clean.csv`
(or the `transactions` SQL table / `vw_monthly_kpis` view)

This guide is written so the dashboard can be rebuilt from scratch in Power BI Desktop:
data model, every DAX measure, page-by-page layout, and interaction design.

---

## 1. Data Model

**Get Data → Text/CSV** → `fintech_transactions_clean.csv` (or connect to SQL Server/Postgres
and point at the `transactions` table / `vw_monthly_kpis` view for a live-connection setup).

### 1.1 Recommended star-schema split (Power Query)

Even though the source is one flat table, split it into a star schema inside Power Query for
performance and cleaner DAX:

| Table | Grain | Key columns |
|---|---|---|
| **Fact_Transactions** | 1 row per transaction | Transaction_ID, Customer_ID, dates, amount, status, fraud flag, cashback, etc. |
| **Dim_Date** | 1 row per calendar day (Jan 1 – Dec 31 2024) | Date, Day, Weekday, Month, MonthNo, Quarter, Year, Is_Weekend |
| **Dim_Customer** | 1 row per Customer_ID | Age, Gender, Occupation, Income_Group, City, State, Customer_Segment |
| **Dim_Merchant** | 1 row per Merchant | Merchant, Merchant_Category, Merchant_City, Merchant_State |
| **Dim_Bank** | 1 row per Bank_Name | Bank_Name, Ownership (Public/Private) |

Build `Dim_Date` with a calculated table (DAX below), and build `Dim_Customer` / `Dim_Merchant`
via **Power Query → Reference → Remove Duplicates** on the relevant columns from the fact table.
Relationships: all Dim tables → Fact_Transactions, **1-to-many, single direction**.

### 1.2 Calculated table — Dim_Date

```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR ( DATE(2024,1,1), DATE(2024,12,31) ),
    "Day", DAY([Date]),
    "Weekday", FORMAT([Date], "dddd"),
    "WeekdayNo", WEEKDAY([Date], 2),
    "Is_Weekend", WEEKDAY([Date], 2) > 5,
    "Month", FORMAT([Date], "mmmm"),
    "MonthNo", MONTH([Date]),
    "MonthShort", FORMAT([Date], "mmm"),
    "Quarter", "Q" & FORMAT([Date], "q"),
    "Year", YEAR([Date]),
    "MonthYear", FORMAT([Date], "mmm yyyy")
)
```

Mark this table as a **Date Table** (Table tools → Mark as Date Table → `Date` column).

### 1.3 Calculated columns on Fact_Transactions

```dax
Amount_Tier =
SWITCH (
    TRUE(),
    Fact_Transactions[Transaction_Amount] < 500, "Micro (<500)",
    Fact_Transactions[Transaction_Amount] < 2000, "Small (500-2K)",
    Fact_Transactions[Transaction_Amount] < 10000, "Medium (2K-10K)",
    Fact_Transactions[Transaction_Amount] < 50000, "Large (10K-50K)",
    "Very Large (50K+)"
)

Time_of_Day =
VAR h = HOUR(Fact_Transactions[Transaction_Time])
RETURN
SWITCH ( TRUE(),
    h >= 5 && h < 12, "Morning",
    h >= 12 && h < 17, "Afternoon",
    h >= 17 && h < 21, "Evening",
    "Night"
)

Is_Fraud_Numeric = IF ( Fact_Transactions[Fraud_Flag] = "Yes", 1, 0 )
Is_Failed_Numeric = IF ( Fact_Transactions[Transaction_Status] = "Failed", 1, 0 )
Is_Success_Numeric = IF ( Fact_Transactions[Transaction_Status] = "Success", 1, 0 )
```

---

## 2. DAX Measures (organized by KPI group)

Create a dedicated **measure table** called `_Measures` (a blank table with no columns, used
purely to hold measures so they're easy to find in the Fields pane).

### 2.1 Core Volume & Revenue

```dax
Total Transactions = COUNTROWS ( Fact_Transactions )

Total Amount =
CALCULATE ( SUM ( Fact_Transactions[Transaction_Amount] ), Fact_Transactions[Transaction_Status] = "Success" )

Average Transaction Value =
DIVIDE ( [Total Amount], CALCULATE ( COUNTROWS(Fact_Transactions), Fact_Transactions[Transaction_Status]="Success" ) )

Median Transaction Value =
CALCULATE ( MEDIAN ( Fact_Transactions[Transaction_Amount] ), Fact_Transactions[Transaction_Status] = "Success" )

Total Customers = DISTINCTCOUNT ( Fact_Transactions[Customer_ID] )

Returning Customers =
CALCULATE (
    DISTINCTCOUNT ( Fact_Transactions[Customer_ID] ),
    FILTER ( VALUES ( Fact_Transactions[Customer_ID] ),
        CALCULATE ( COUNTROWS ( Fact_Transactions ) ) > 1 )
)
```

### 2.2 Success / Failure / Fraud Rates

```dax
Success Rate % =
DIVIDE ( CALCULATE ( COUNTROWS(Fact_Transactions), Fact_Transactions[Transaction_Status]="Success" ),
         [Total Transactions] )

Failure Rate % =
DIVIDE ( CALCULATE ( COUNTROWS(Fact_Transactions), Fact_Transactions[Transaction_Status]="Failed" ),
         [Total Transactions] )

Fraud Rate % =
DIVIDE ( CALCULATE ( COUNTROWS(Fact_Transactions), Fact_Transactions[Fraud_Flag]="Yes" ),
         [Total Transactions] )

Fraud Exposure (Rs) =
CALCULATE ( SUM(Fact_Transactions[Transaction_Amount]), Fact_Transactions[Fraud_Flag]="Yes" )
```

### 2.3 Cashback / Rewards

```dax
Total Cashback = SUM ( Fact_Transactions[Cashback] )

Average Cashback per Transaction = DIVIDE ( [Total Cashback], [Total Transactions] )

Cashback as % of Revenue = DIVIDE ( [Total Cashback], [Total Amount] )

Total Reward Points = SUM ( Fact_Transactions[Reward_Points] )
```

### 2.4 Growth & Time Intelligence (requires Dim_Date marked as date table)

```dax
Prior Month Amount = CALCULATE ( [Total Amount], DATEADD ( Dim_Date[Date], -1, MONTH ) )

Monthly Growth % = DIVIDE ( [Total Amount] - [Prior Month Amount], [Prior Month Amount] )

YTD Amount = TOTALYTD ( [Total Amount], Dim_Date[Date] )

Prior Year Amount = CALCULATE ( [Total Amount], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) )

Customer Growth % =
VAR CurrCustomers = [Total Customers]
VAR PrevCustomers = CALCULATE ( [Total Customers], DATEADD ( Dim_Date[Date], -1, MONTH ) )
RETURN DIVIDE ( CurrCustomers - PrevCustomers, PrevCustomers )
```

### 2.5 Ranking measures (power top-N visuals & Key Influencers)

```dax
Top Merchant =
CALCULATE (
    SELECTCOLUMNS ( TOPN ( 1, VALUES(Fact_Transactions[Merchant]), [Total Amount] ), "m", Fact_Transactions[Merchant] )
)  -- used inside a Card via a variable table; simpler alternative below:

Top Merchant (simple) =
VAR t = TOPN ( 1, ALL(Fact_Transactions[Merchant]), CALCULATE([Total Amount]) )
RETURN CONCATENATEX ( t, Fact_Transactions[Merchant] )

Top State (simple) =
VAR t = TOPN ( 1, ALL(Fact_Transactions[State]), CALCULATE([Total Amount]) )
RETURN CONCATENATEX ( t, Fact_Transactions[State] )

Top Bank (simple) =
VAR t = TOPN ( 1, ALL(Fact_Transactions[Bank_Name]), CALCULATE([Total Amount]) )
RETURN CONCATENATEX ( t, Fact_Transactions[Bank_Name] )

Merchant Rank = RANKX ( ALL(Fact_Transactions[Merchant]), CALCULATE([Total Amount]) )
```

### 2.6 Financial analysis measures (feeds Step 6)

```dax
Customer Lifetime Value =
DIVIDE ( [Total Amount], [Total Customers] )   -- simple CLV proxy; see Step 6 for cohort-based CLV

ARPU (Average Revenue Per Customer) = DIVIDE ( [Total Amount], [Total Customers] )

Merchant Revenue Share % =
DIVIDE ( [Total Amount], CALCULATE ( [Total Amount], ALL ( Fact_Transactions[Merchant] ) ) )

Return on Cashback =
DIVIDE ( [Total Amount] - [Total Cashback], [Total Cashback] )

Risk Score (0-100) =
VAR failRate = [Failure Rate %]
VAR fraudRate = [Fraud Rate %]
RETURN ROUND ( ( fraudRate * 0.7 + failRate * 0.3 ) * 100, 1 )
```

---

## 3. Theme & Colors

- **Base theme**: custom JSON theme (Power BI: View → Themes → Browse for themes), built on the
  validated palette used throughout this project for consistency with the Python/matplotlib charts:
  - Primary accent (bars/lines, magnitude): `#2a78d6` (blue)
  - Secondary categorical hues in fixed order: `#eb6834` orange, `#1baf7a` aqua, `#eda100` yellow,
    `#e87ba4` magenta, `#008300` green, `#4a3aa7` violet, `#e34948` red
  - Status colors (reserved — never reused for a generic series): Good `#0ca30c`,
    Warning `#fab219`, Critical `#d03b3b`
  - Background/surface: `#fcfcfb` (light) — page background `#f9f9f7`
  - Text: primary `#0b0b0b`, secondary `#52514e`, muted/axis `#898781`
- **Typography**: Segoe UI (Power BI default) throughout; card KPI numbers at 28-32pt bold, axis
  labels at 9-10pt.
- **Layout grid**: 16:9 canvas (1280×720), 12-column implicit grid, 8px spacing between visuals.

---

## 4. Page-by-Page Layout

### Page 1 — Executive Overview

- **Top strip (Cards)**: Total Transactions · Total Amount · Success Rate % · Fraud Rate % ·
  Average Transaction Value · Monthly Growth %
- **Line Chart**: Monthly Total Amount trend (with YTD)
- **Donut Chart**: Transaction share by Payment Mode
- **Stacked Column**: Transaction Status (Success/Failed/Pending) by Month
- **Map (Bubble/Filled)**: Transaction value by State (uses Latitude/Longitude or State shapes)
- **Slicers (top of page, one row)**: Date range, Payment Mode, State, Customer Segment

### Page 2 — Revenue & Merchant Performance

- **Treemap**: Revenue by Merchant Category → Merchant (drill)
- **Bar Chart**: Top 10 Merchants by Revenue
- **Ribbon Chart**: Payment mode rank changes month-to-month (shows share shifts)
- **Matrix**: Bank × Payment Mode revenue cross-tab, with conditional formatting data bars
- **Scatter Plot**: Merchant Category — Avg Transaction Value (x) vs Failure Rate % (y),
  bubble size = Revenue → quickly spots "high value, high risk" categories

### Page 3 — Customer Insights

- **Cards**: Total Customers · Returning Customers · ARPU · Customer Growth %
- **Bar Chart**: Revenue by Age Group / Income Group (toggle via bookmark, see §6)
- **Donut Chart**: Customer Segment mix
- **Decomposition Tree**: Total Amount broken down by Customer_Segment → State → Payment_Mode →
  Merchant_Category (lets a viewer explore top revenue drivers interactively)
- **Key Influencers visual**: analyzes what drives `Is_Fraud_Numeric = 1` or high `Transaction_Amount`
  (see §7)

### Page 4 — Risk & Fraud

- **Cards**: Fraud Rate % · Fraud Exposure (Rs) · Failure Rate % · Risk Score
- **Line Chart**: Fraud incidents over time (daily/weekly)
- **Bar Chart**: Fraud Rate % by Payment Mode / by Device Type
- **Waterfall Chart**: Bridge from Total Transactions → (minus) Failed → (minus) Fraud-flagged →
  Net Clean Transactions
- **Matrix**: Failure Reason × Payment Mode, counts with data bars
- **Table/Detail visual**: Fraud watchlist (bound to `vw_fraud_watchlist` if using the SQL source)

### Page 5 — Drill-through: Customer / Merchant Detail

- Set as a **drill-through page** (Format → Drill through) targeted from any Customer_ID or
  Merchant visual on Pages 1-4.
- Shows: customer/merchant profile card, their full transaction table (Table visual), a small
  trend line of their monthly spend, and their fraud/failure flags.

### Tooltip Page — "Transaction Detail Tooltip"

- A small (~300×200px) hidden page set as a **Tooltip page** (Format → Page information → Allow
  use as tooltip) showing Transaction_Amount, Status, Merchant, and Fraud_Flag — assigned as the
  custom tooltip on Page 1's map and Page 2's scatter plot.

---

## 5. Visual-by-Visual Explanation

| Visual | Page | Why this chart type |
|---|---|---|
| Cards | All | Instant, unambiguous KPI reading — no interpretation needed |
| Line Chart | 1, 4 | Best form for trend-over-time (monthly revenue, fraud incidents) |
| Donut Chart | 1, 3 | Share-of-whole with ≤5 categories (Payment Mode, Customer Segment) reads fine as a donut; avoided for >5-category breakdowns in favor of bar/treemap |
| Stacked Column | 1 | Compares both total volume AND status composition per month in one visual |
| Treemap | 2 | Two-level hierarchical share (Category → Merchant) where area intuitively signals revenue size |
| Bar Chart (horizontal) | 2, 3, 4 | Best for ranked category comparison — easier to read exact order than a donut/pie |
| Ribbon Chart | 2 | Purpose-built for showing rank changes over time between categories (payment mode share shifts) |
| Matrix | 2, 4 | Cross-tabulation with conditional formatting for a spreadsheet-like dense view |
| Scatter Plot | 2 | Reveals the relationship between two continuous measures (value vs risk) that a bar chart can't show |
| Decomposition Tree | 3 | Lets a non-technical exec self-serve "why is revenue X" without writing a query |
| Key Influencers | 3 | Automatically surfaces which categorical factors most affect a target (fraud, high value) |
| Waterfall | 4 | Purpose-built to show a sequential bridge (Total → Failed → Fraud → Net) |
| Map | 1 | Geographic distribution is immediately intuitive on a map vs a state list |
| Slicers | 1 (persist across pages via sync) | Lets any stakeholder self-filter without editing the report |

---

## 6. Bookmarks

1. **"Age View" / "Income View"** bookmarks on Page 3 — two versions of the same bar chart
   visual (one bound to Age_Group, one to Income_Group), toggled via a bookmark-driven button
   group, so a single visual "changes" instead of cluttering the page with two charts.
2. **"Default Reset"** bookmark on Page 1 — clears all slicer selections (Home button icon).
3. **"Fraud Focus"** bookmark on Page 4 — pre-applies `Fraud_Flag = Yes` filter for a one-click
   "show me only fraud" view, toggled back by a paired "All Transactions" bookmark.

Build via **View → Bookmarks pane → Add**, then assign each to a Button (Insert → Buttons) with
Action type = Bookmark.

## 7. Key Influencers Configuration

- **Analyze**: `Fraud_Flag` (categorical, "Yes")
- **Explain by**: Payment_Mode, Device_Type, Transaction_Channel, Time_of_Day, Amount_Tier,
  Customer_Segment, State
- A second Key Influencers visual analyzes `Transaction_Status = "Failed"` explained by the same
  fields, to separately surface failure (not just fraud) drivers.

## 8. Drill-through Configuration

- Target page: "Customer / Merchant Detail" (Page 5)
- Drill-through fields: `Customer_ID`, `Merchant`
- Enabled from: any visual containing Customer_ID or Merchant on Pages 1-4 (right-click → Drill
  through)
- "Keep all filters" turned ON so the context (e.g., selected month) carries through.

## 9. Tooltip Page Configuration

- Page size: Custom 320×240 px, Page information → "Allow use as a tooltip" = ON
- Applied to: Map visual (Page 1) and Scatter Plot (Page 2) via Format → Tooltip → Type = Report
  page → select "Transaction Detail Tooltip"

---

## 10. Suggested Build Order

1. Load data, build Dim_Date, mark as date table, build relationships.
2. Add calculated columns (§1.3).
3. Build the `_Measures` table and add all DAX measures (§2), testing each in a Card visual.
4. Apply the custom theme JSON (§3).
5. Build Page 1, then 2, 3, 4 in order — reuse visual formatting via **Format painter** /
   "Copy visual" for consistency.
6. Add drill-through page and tooltip page last (they depend on the main visuals existing).
7. Add bookmarks and buttons.
8. Publish to Power BI Service; schedule a daily refresh if connected to a live SQL source.

---
*Screenshots of the finished dashboard belong in `Dashboard Screenshots/` — see the main README
for the expected file names.*
