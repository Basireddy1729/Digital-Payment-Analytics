"""
FinTech Payment Transaction Analysis
Script: 04_financial_analysis.py

Purpose:
    Computes the finance-specific metrics requested in Step 6 of the project
    brief: growth rates, CLV, ARPU, merchant/bank/payment-mode performance,
    risk score, fraud exposure, and cashback ROI. Writes:
      (1) a plain-text explanation report (Documentation/03_Financial_Analysis_Report.txt)
      (2) a multi-sheet Excel workbook (Excel/FinTech_Financial_Analysis.xlsx)
          for finance-team consumption (formulas visible, no code needed).

Every metric function includes a docstring explaining the business meaning of
the formula — used verbatim in Documentation/03_Financial_Analysis_Report.txt.

Run:
    python Python/04_financial_analysis.py
Input:
    Dataset/fintech_transactions_clean.csv
Output:
    Documentation/03_Financial_Analysis_Report.txt
    Excel/FinTech_Financial_Analysis.xlsx
"""

import os
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.chart import BarChart, LineChart, Reference

BASE = os.path.dirname(__file__)
CLEAN_PATH = os.path.join(BASE, "..", "Dataset", "fintech_transactions_clean.csv")
REPORT_PATH = os.path.join(BASE, "..", "Documentation", "03_Financial_Analysis_Report.txt")
EXCEL_PATH = os.path.join(BASE, "..", "Excel", "FinTech_Financial_Analysis.xlsx")

MONTH_ORDER = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

report_lines = []


def log(line=""):
    print(line)
    report_lines.append(line)


def section(title, explanation=""):
    log("\n" + "=" * 78)
    log(title)
    if explanation:
        log(explanation)
    log("=" * 78)


# ----------------------------------------------------------------------
# METRIC FUNCTIONS
# ----------------------------------------------------------------------

def growth_rate(df, date_col, value_col, freq_col, agg="sum"):
    """
    Month-over-month growth rate = (Current period value - Prior period value) / Prior period value.
    Business meaning: the single most-watched finance metric — is the business
    accelerating or decelerating, independent of absolute scale.

    NOTE: when freq_col is the Month *name* (e.g. "January"), a plain groupby()
    sorts alphabetically (April, August, December, February, ...), so pct_change()
    would silently compute each row's "growth" against the wrong prior month. We
    reindex to calendar order (MONTH_ORDER) BEFORE calling pct_change() so every
    delta is against the true previous calendar month.
    """
    if agg == "count":
        monthly = df.groupby(freq_col)[value_col].count()
    else:
        monthly = df.groupby(freq_col)[value_col].sum()
    if freq_col == "Month":
        monthly = monthly.reindex(MONTH_ORDER)
    growth = monthly.pct_change() * 100
    return monthly, growth


def customer_lifetime_value(df):
    """
    CLV (simple historical proxy) = Total revenue from a customer over the observed period.
    A full predictive CLV would multiply (Avg Order Value x Purchase Frequency x Avg Customer
    Lifespan); here we report the historical-realized version, which is the correct proxy for
    an 12-month analysis window, and note the fuller formula in the report.
    """
    clv = df.groupby("Customer_ID")["Transaction_Amount"].sum()
    return clv


def arpu(df):
    """
    ARPU (Average Revenue Per Customer/User) = Total Revenue / Total Distinct Customers.
    Business meaning: how much revenue, on average, each active customer generates —
    the standard SaaS/FinTech unit-economics metric used to size CAC payback.
    """
    return df["Transaction_Amount"].sum() / df["Customer_ID"].nunique()


def success_failure_ratio(df):
    """
    Success Ratio = Successful transactions / Total transactions.
    Failure Ratio = Failed transactions / Total transactions.
    Business meaning: direct proxy for platform reliability and lost-revenue risk;
    every failed transaction is a transaction that generated zero fee revenue.
    """
    total = len(df)
    succ = (df["Transaction_Status"] == "Success").sum() / total
    fail = (df["Transaction_Status"] == "Failed").sum() / total
    return succ, fail


def risk_score(df):
    """
    Risk Score (0-100, higher = riskier) = 70% weight on Fraud Rate + 30% weight on Failure Rate,
    each rescaled to a 0-100 index. Weighting reflects that confirmed fraud is a direct financial
    loss while failures are largely an operational/CX cost (still important, but less severe per
    incident) — a common weighting pattern in vendor risk-scoring models.
    """
    fraud_rate = (df["Fraud_Flag"] == "Yes").mean()
    fail_rate = (df["Transaction_Status"] == "Failed").mean()
    return round((fraud_rate * 0.7 + fail_rate * 0.3) * 100, 2), fraud_rate, fail_rate


def fraud_exposure(df):
    """
    Fraud Exposure (Rs) = Sum of Transaction_Amount for all Fraud_Flag = 'Yes' transactions.
    Business meaning: the direct rupee value at risk from confirmed fraud — the number a
    risk/finance team reports to leadership and regulators.
    """
    return df.loc[df["Fraud_Flag"] == "Yes", "Transaction_Amount"].sum()


def return_on_cashback(df):
    """
    Return on Cashback = (Revenue generated - Cashback cost) / Cashback cost.
    Business meaning: for every Rupee spent on cashback incentives, how many Rupees of
    transaction revenue did the business generate — the ROI test for a loyalty/incentive budget.
    """
    success = df[df["Transaction_Status"] == "Success"]
    revenue = success["Transaction_Amount"].sum()
    cashback = success["Cashback"].sum()
    return (revenue - cashback) / cashback if cashback else np.nan, revenue, cashback


def customer_profitability(df):
    """
    Customer Profitability (proxy) = Net Value per customer = Total Transaction Amount
    - Total Cashback paid to that customer. A customer with high spend but very high cashback
    consumption can be less profitable than a moderate-spend, low-incentive customer.
    """
    success = df[df["Transaction_Status"] == "Success"]
    g = success.groupby("Customer_ID").agg(
        total_spend=("Transaction_Amount", "sum"),
        total_cashback=("Cashback", "sum")
    )
    g["net_profitability"] = g["total_spend"] - g["total_cashback"]
    return g


def main():
    df = pd.read_csv(CLEAN_PATH, parse_dates=["Transaction_Date"])
    success = df[df["Transaction_Status"] == "Success"].copy()

    log("FINTECH PAYMENT TRANSACTION ANALYSIS — FINANCIAL ANALYSIS REPORT (Step 6)")
    log(f"Period analyzed: {df['Transaction_Date'].min().date()} to {df['Transaction_Date'].max().date()}")

    # 1. Transaction & Revenue Growth
    section("1. TRANSACTION GROWTH & REVENUE GROWTH",
            "Formula: MoM Growth % = (Current Month Value - Prior Month Value) / Prior Month Value * 100")
    monthly_txns, txn_growth = growth_rate(df, "Transaction_Date", "Transaction_ID", "Month", agg="count")
    monthly_rev, rev_growth = growth_rate(success, "Transaction_Date", "Transaction_Amount", "Month")
    for m in MONTH_ORDER:
        g = rev_growth.get(m, np.nan)
        g_str = f"{g:+.1f}%" if pd.notna(g) else "  n/a"
        log(f"  {m:<10} Revenue: Rs {monthly_rev.get(m, 0):>13,.0f}   MoM Growth: {g_str}")

    # 2. Customer Growth
    section("2. CUSTOMER GROWTH",
            "Formula: New unique customers acquired per month (first transaction date in that month)")
    first_txn = df.groupby("Customer_ID")["Transaction_Date"].min().dt.to_period("M")
    new_cust_by_month = first_txn.value_counts().sort_index()
    for period, cnt in new_cust_by_month.items():
        log(f"  {str(period):<10} New customers: {cnt:,}")

    # 3. CLV & ARPU
    section("3. CUSTOMER LIFETIME VALUE (CLV) & ARPU",
            "CLV = historical total revenue per customer. ARPU = Total Revenue / Distinct Customers.")
    clv = customer_lifetime_value(success)
    arpu_val = arpu(success)
    log(f"  Average CLV (per customer):  Rs {clv.mean():,.2f}")
    log(f"  Median CLV (per customer):   Rs {clv.median():,.2f}")
    log(f"  Top 1% CLV threshold:        Rs {clv.quantile(0.99):,.2f}")
    log(f"  ARPU (Average Revenue/User): Rs {arpu_val:,.2f}")

    # 4. Merchant & Payment Mode & Bank Performance
    section("4. MERCHANT / PAYMENT MODE / BANK PERFORMANCE")
    merchant_perf = success.groupby("Merchant")["Transaction_Amount"].sum().sort_values(ascending=False)
    mode_perf = success.groupby("Payment_Mode")["Transaction_Amount"].sum().sort_values(ascending=False)
    bank_perf = success.groupby("Bank_Name")["Transaction_Amount"].sum().sort_values(ascending=False)
    log("Top 5 merchants by revenue:")
    for m, v in merchant_perf.head(5).items():
        log(f"    {m:<20} Rs {v:,.0f}")
    log("Payment mode revenue ranking:")
    for m, v in mode_perf.items():
        log(f"    {m:<15} Rs {v:,.0f}")
    log("Top 5 banks by revenue:")
    for b, v in bank_perf.head(5).items():
        log(f"    {b:<25} Rs {v:,.0f}")

    # 5. Success / Failure Ratio
    section("5. SUCCESS RATIO & FAILURE RATIO",
            "Formula: Ratio = Count of status / Total transaction count")
    succ_ratio, fail_ratio = success_failure_ratio(df)
    log(f"  Success Ratio: {succ_ratio*100:.2f}%")
    log(f"  Failure Ratio: {fail_ratio*100:.2f}%")

    # 6. Risk Score & Fraud Exposure
    section("6. RISK SCORE & FRAUD EXPOSURE",
            "Risk Score = (Fraud Rate x 0.7 + Failure Rate x 0.3) x 100, scaled 0(low)-100(high)")
    rscore, fraud_rate_val, fail_rate_val = risk_score(df)
    exposure = fraud_exposure(df)
    log(f"  Fraud Rate:      {fraud_rate_val*100:.2f}%")
    log(f"  Failure Rate:    {fail_rate_val*100:.2f}%")
    log(f"  Composite Risk Score (0-100): {rscore}")
    log(f"  Total Fraud Exposure: Rs {exposure:,.0f}")

    # 7. Return on Cashback
    section("7. RETURN ON CASHBACK (ROI)",
            "Formula: (Revenue - Cashback Cost) / Cashback Cost")
    roc, revenue, cashback_cost = return_on_cashback(df)
    log(f"  Total Revenue (Success):  Rs {revenue:,.0f}")
    log(f"  Total Cashback Cost:      Rs {cashback_cost:,.0f}")
    log(f"  Cashback as % of Revenue: {cashback_cost/revenue*100:.3f}%")
    log(f"  Return on Cashback:       {roc:,.1f}x  (Rs {roc:,.1f} of net revenue per Rs 1 of cashback spend)")

    # 8. Customer Profitability
    section("8. CUSTOMER PROFITABILITY",
            "Formula: Net Profitability = Total Spend - Total Cashback Received, per customer")
    profitability = customer_profitability(df)
    log(f"  Most profitable customer: {profitability['net_profitability'].idxmax()} "
        f"(Rs {profitability['net_profitability'].max():,.0f} net)")
    log(f"  Average net profitability per customer: Rs {profitability['net_profitability'].mean():,.2f}")

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"\nText report written to: {REPORT_PATH}")

    # ------------------------------------------------------------------
    # EXCEL WORKBOOK
    # ------------------------------------------------------------------
    build_excel_workbook(df, success, monthly_rev, rev_growth, clv, merchant_perf, mode_perf,
                          bank_perf, profitability, rscore, exposure, roc)


HEADER_FILL = PatternFill(start_color="2A78D6", end_color="2A78D6", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
TITLE_FONT = Font(bold=True, size=14, color="0B0B0B")


def style_header_row(ws, row=1):
    for cell in ws[row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")


def write_df(ws, df, start_row=1, index=True):
    rows = dataframe_to_rows(df, index=index, header=True)
    r = start_row
    for row in rows:
        if row == [None] and index:
            continue
        for c, val in enumerate(row, start=1):
            ws.cell(row=r, column=c, value=val)
        r += 1
    style_header_row(ws, start_row)
    for col in ws.columns:
        max_len = max((len(str(c.value)) for c in col if c.value is not None), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 3, 35)
    return r


def build_excel_workbook(df, success, monthly_rev, rev_growth, clv, merchant_perf, mode_perf,
                          bank_perf, profitability, rscore, exposure, roc):
    wb = Workbook()

    # --- Sheet 1: KPI Summary ---
    ws = wb.active
    ws.title = "KPI Summary"
    ws["A1"] = "FinTech Payment Transaction Analysis — KPI Summary"
    ws["A1"].font = TITLE_FONT
    kpis = [
        ("Total Transactions", len(df)),
        ("Total Revenue (Success, Rs)", round(success["Transaction_Amount"].sum(), 2)),
        ("Average Transaction Value (Rs)", round(success["Transaction_Amount"].mean(), 2)),
        ("Median Transaction Value (Rs)", round(success["Transaction_Amount"].median(), 2)),
        ("Success Rate (%)", round((df["Transaction_Status"] == "Success").mean() * 100, 2)),
        ("Failure Rate (%)", round((df["Transaction_Status"] == "Failed").mean() * 100, 2)),
        ("Fraud Rate (%)", round((df["Fraud_Flag"] == "Yes").mean() * 100, 3)),
        ("Composite Risk Score (0-100)", rscore),
        ("Total Fraud Exposure (Rs)", round(exposure, 2)),
        ("Total Cashback Paid (Rs)", round(success["Cashback"].sum(), 2)),
        ("Return on Cashback (x)", round(roc, 2)),
        ("Total Unique Customers", df["Customer_ID"].nunique()),
        ("Average CLV (Rs)", round(clv.mean(), 2)),
        ("ARPU (Rs)", round(success["Transaction_Amount"].sum() / df["Customer_ID"].nunique(), 2)),
    ]
    ws.append([])
    ws.append(["Metric", "Value"])
    for k, v in kpis:
        ws.append([k, v])
    style_header_row(ws, 3)
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 20

    # --- Sheet 2: Monthly Revenue & Growth (with chart) ---
    ws2 = wb.create_sheet("Monthly Trend")
    trend_df = pd.DataFrame({"Month": monthly_rev.index, "Revenue": monthly_rev.values,
                              "MoM_Growth_%": rev_growth.values})
    write_df(ws2, trend_df, index=False)
    chart = LineChart()
    chart.title = "Monthly Revenue Trend"
    chart.y_axis.title = "Revenue (Rs)"
    data = Reference(ws2, min_col=2, min_row=1, max_row=13)
    cats = Reference(ws2, min_col=1, min_row=2, max_row=13)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws2.add_chart(chart, "F2")

    # --- Sheet 3: Merchant Performance ---
    ws3 = wb.create_sheet("Merchant Performance")
    write_df(ws3, merchant_perf.head(20).reset_index().rename(
        columns={"Merchant": "Merchant", "Transaction_Amount": "Revenue"}), index=False)

    # --- Sheet 4: Payment Mode & Bank Performance ---
    ws4 = wb.create_sheet("Mode & Bank Performance")
    write_df(ws4, mode_perf.reset_index().rename(columns={"Transaction_Amount": "Revenue"}), index=False)
    r2 = mode_perf.shape[0] + 4
    write_df(ws4, bank_perf.reset_index().rename(columns={"Transaction_Amount": "Revenue"}),
             start_row=r2, index=False)
    chart2 = BarChart()
    chart2.title = "Revenue by Payment Mode"
    data2 = Reference(ws4, min_col=2, min_row=1, max_row=mode_perf.shape[0] + 1)
    cats2 = Reference(ws4, min_col=1, min_row=2, max_row=mode_perf.shape[0] + 1)
    chart2.add_data(data2, titles_from_data=True)
    chart2.set_categories(cats2)
    ws4.add_chart(chart2, "E2")

    # --- Sheet 5: Customer Profitability ---
    ws5 = wb.create_sheet("Customer Profitability")
    top_profit = profitability.sort_values("net_profitability", ascending=False).head(50).reset_index()
    write_df(ws5, top_profit, index=False)

    os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
    wb.save(EXCEL_PATH)
    print(f"Excel workbook written to: {EXCEL_PATH}")


if __name__ == "__main__":
    main()
