"""
FinTech Payment Transaction Analysis
Script: 03_eda_analysis.py

Purpose:
    Exploratory Data Analysis (EDA) on the cleaned transaction dataset.
    Answers the full set of business/analytical questions defined in the
    project brief and saves professional matplotlib visualizations plus a
    plain-text summary report for the documentation/report deck.

Design notes on charts:
    - matplotlib only (per spec), styled consistently (single accent hue for
      ranked/magnitude bars, a small fixed categorical palette for multi-series
      comparisons, status colors reserved for success/failed/fraud).
    - No pie/donut charts here: bar charts are used for share-of-total
      comparisons because they are easier to read accurately (matches modern
      dataviz best practice); Power BI (Step 5) uses donut charts explicitly
      where the brief calls for them.
    - Every chart is saved as a PNG at 150 DPI for direct use in the report
      and presentation deliverables.

Run:
    python Python/03_eda_analysis.py
Input:
    Dataset/fintech_transactions_clean.csv
Output:
    Documentation/EDA_Charts/*.png
    Documentation/02_EDA_Summary_Report.txt
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ----------------------------------------------------------------------
# 0. PATHS & STYLE (see Documentation/ style rationale in module docstring)
# ----------------------------------------------------------------------
BASE = os.path.dirname(__file__)
CLEAN_PATH = os.path.join(BASE, "..", "Dataset", "fintech_transactions_clean.csv")
CHART_DIR = os.path.join(BASE, "..", "Documentation", "EDA_Charts")
REPORT_PATH = os.path.join(BASE, "..", "Documentation", "02_EDA_Summary_Report.txt")

os.makedirs(CHART_DIR, exist_ok=True)

# Validated palette (see dataviz skill reference) — light-surface variant
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"

BLUE = "#2a78d6"       # sequential / single-series magnitude
ORANGE = "#eb6834"
AQUA = "#1baf7a"
YELLOW = "#eda100"
MAGENTA = "#e87ba4"
GREEN = "#008300"
VIOLET = "#4a3aa7"
RED = "#e34948"
CATEGORICAL = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]

STATUS_GOOD = "#0ca30c"
STATUS_WARNING = "#fab219"
STATUS_CRITICAL = "#d03b3b"

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "axes.edgecolor": BASELINE,
    "axes.labelcolor": INK_SECONDARY,
    "text.color": INK,
    "xtick.color": INK_SECONDARY,
    "ytick.color": INK_SECONDARY,
    "grid.color": GRIDLINE,
    "font.family": "sans-serif",
    "font.size": 10.5,
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def savefig(fig, name):
    path = os.path.join(CHART_DIR, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  saved {name}")


def format_inr(ax, axis="y"):
    fmt = mticker.FuncFormatter(lambda x, _: f"₹{x/1e5:,.1f}L" if x >= 1e5 else f"₹{x:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# ----------------------------------------------------------------------
# REPORT BUFFER — every printed insight is also written to a .txt report
# ----------------------------------------------------------------------
report_lines = []


def log(line=""):
    print(line)
    report_lines.append(line)


def section(title):
    log("\n" + "=" * 78)
    log(title)
    log("=" * 78)


def main():
    df = pd.read_csv(CLEAN_PATH, parse_dates=["Transaction_Date", "Transaction_DateTime"])
    success = df[df["Transaction_Status"] == "Success"]

    log("FINTECH PAYMENT TRANSACTION ANALYSIS — EDA SUMMARY REPORT")
    log(f"Dataset: {len(df):,} transactions | Period: {df['Transaction_Date'].min().date()} "
        f"to {df['Transaction_Date'].max().date()}")

    # ------------------------------------------------------------------
    # Q1-Q4: Volume & central tendency
    # ------------------------------------------------------------------
    section("1. VOLUME & CENTRAL TENDENCY")
    total_txns = len(df)
    total_volume = success["Transaction_Amount"].sum()
    avg_txn = success["Transaction_Amount"].mean()
    median_txn = success["Transaction_Amount"].median()
    log(f"Total transactions:            {total_txns:,}")
    log(f"Total payment volume (Success): Rs {total_volume:,.0f}")
    log(f"Average transaction value:      Rs {avg_txn:,.2f}")
    log(f"Median transaction value:       Rs {median_txn:,.2f}")
    log(f"Std deviation:                  Rs {success['Transaction_Amount'].std():,.2f}")

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.hist(success["Transaction_Amount"], bins=60, color=BLUE, edgecolor=SURFACE, linewidth=0.3)
    ax.axvline(median_txn, color=RED, linestyle="--", linewidth=1.5, label=f"Median Rs{median_txn:,.0f}")
    ax.set_title("Distribution of Transaction Amount (Successful Transactions)")
    ax.set_xlabel("Transaction Amount (Rs)")
    ax.set_ylabel("Number of Transactions")
    ax.legend(frameon=False)
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "01_transaction_amount_distribution.png")

    # ------------------------------------------------------------------
    # Q5: Payment mode distribution
    # ------------------------------------------------------------------
    section("2. PAYMENT MODE DISTRIBUTION")
    pm = df["Payment_Mode"].value_counts()
    pm_share = (pm / pm.sum() * 100).round(1)
    for mode, cnt in pm.items():
        log(f"  {mode:<15} {cnt:>7,} txns  ({pm_share[mode]}%)")

    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(pm.index, pm.values, color=BLUE, width=0.6)
    for i, v in enumerate(pm.values):
        ax.text(i, v + total_txns * 0.005, f"{v/total_txns*100:.1f}%", ha="center", fontsize=9, color=INK_SECONDARY)
    ax.set_title("Transaction Volume by Payment Mode")
    ax.set_ylabel("Number of Transactions")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "02_payment_mode_distribution.png")

    # ------------------------------------------------------------------
    # Q6/Q25/Q26: State-wise (top & bottom)
    # ------------------------------------------------------------------
    section("3. STATE-WISE TRANSACTION ANALYSIS")
    state_amt = success.groupby("State")["Transaction_Amount"].sum().sort_values(ascending=False)
    log("Top 5 states by transaction value:")
    for s, v in state_amt.head(5).items():
        log(f"  {s:<20} Rs {v:,.0f}")
    log("Bottom 5 states by transaction value:")
    for s, v in state_amt.tail(5).items():
        log(f"  {s:<20} Rs {v:,.0f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    top15 = state_amt.head(15).sort_values()
    ax.barh(top15.index, top15.values, color=BLUE)
    ax.set_title("Top 15 States by Transaction Value")
    format_inr(ax, axis="x")
    ax.grid(axis="x", linewidth=0.6)
    savefig(fig, "03_top_states_by_value.png")

    # ------------------------------------------------------------------
    # Q7/Q20: Merchant-wise / top merchants
    # ------------------------------------------------------------------
    section("4. MERCHANT-WISE ANALYSIS")
    merch_amt = success.groupby("Merchant")["Transaction_Amount"].sum().sort_values(ascending=False)
    log("Top 10 merchants by transaction value:")
    for m, v in merch_amt.head(10).items():
        log(f"  {m:<22} Rs {v:,.0f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    top10m = merch_amt.head(10).sort_values()
    ax.barh(top10m.index, top10m.values, color=BLUE)
    ax.set_title("Top 10 Merchants by Transaction Value")
    format_inr(ax, axis="x")
    ax.grid(axis="x", linewidth=0.6)
    savefig(fig, "04_top_merchants.png")

    # ------------------------------------------------------------------
    # Q8: Hourly trend
    # ------------------------------------------------------------------
    section("5. HOURLY TREND")
    hourly = df.groupby("Transaction_Hour").size()
    peak_hour = hourly.idxmax()
    log(f"Peak transaction hour: {peak_hour}:00 with {hourly.max():,} transactions")

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(hourly.index, hourly.values, color=BLUE, linewidth=2.2)
    ax.fill_between(hourly.index, hourly.values, color=BLUE, alpha=0.12)
    ax.set_title("Transaction Volume by Hour of Day")
    ax.set_xlabel("Hour (24h)")
    ax.set_ylabel("Number of Transactions")
    ax.set_xticks(range(0, 24, 2))
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "05_hourly_trend.png")

    # ------------------------------------------------------------------
    # Q9/Q23: Daily (weekday) trend + weekend vs weekday
    # ------------------------------------------------------------------
    section("6. DAILY / WEEKDAY TREND & WEEKEND VS WEEKDAY")
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    daily = df.groupby("Weekday").size().reindex(weekday_order)
    log("Transactions by weekday:")
    for d, v in daily.items():
        log(f"  {d:<10} {v:,}")

    weekend_avg = df[df["Is_Weekend"] == True].groupby("Transaction_Date").size().mean()
    weekday_avg = df[df["Is_Weekend"] == False].groupby("Transaction_Date").size().mean()
    uplift = (weekend_avg / weekday_avg - 1) * 100
    log(f"Avg transactions/day — Weekday: {weekday_avg:.0f} | Weekend: {weekend_avg:.0f} "
        f"| Weekend uplift: {uplift:+.1f}%")

    fig, ax = plt.subplots(figsize=(8, 4.2))
    colors = [ORANGE if d in ("Saturday", "Sunday") else BLUE for d in weekday_order]
    ax.bar(daily.index, daily.values, color=colors)
    ax.set_title("Transaction Volume by Day of Week (Orange = Weekend)")
    ax.set_ylabel("Number of Transactions")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "06_weekday_trend.png")

    # ------------------------------------------------------------------
    # Q10/Q11: Monthly & Quarterly trend
    # ------------------------------------------------------------------
    section("7. MONTHLY & QUARTERLY TREND")
    month_order = ["January", "February", "March", "April", "May", "June", "July",
                   "August", "September", "October", "November", "December"]
    monthly = success.groupby("Month")["Transaction_Amount"].sum().reindex(month_order)
    log("Monthly transaction value:")
    for m, v in monthly.items():
        log(f"  {m:<10} Rs {v:,.0f}")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly.index, monthly.values, color=BLUE, linewidth=2.2, marker="o", markersize=4)
    ax.fill_between(range(len(monthly)), monthly.values, color=BLUE, alpha=0.10)
    ax.set_title("Monthly Transaction Value Trend (Festive Season Uplift Visible Oct-Dec)")
    format_inr(ax)
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "07_monthly_trend.png")

    quarterly = success.groupby("Quarter")["Transaction_Amount"].sum().reindex(["Q1", "Q2", "Q3", "Q4"])
    log("Quarterly transaction value:")
    for q, v in quarterly.items():
        log(f"  {q}  Rs {v:,.0f}")

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.bar(quarterly.index, quarterly.values, color=BLUE, width=0.55)
    ax.set_title("Quarterly Transaction Value")
    format_inr(ax)
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "08_quarterly_trend.png")

    # ------------------------------------------------------------------
    # Q12-Q14: Age, income, gender
    # ------------------------------------------------------------------
    section("8. DEMOGRAPHIC ANALYSIS (AGE / INCOME / GENDER)")
    age_group = success.groupby("Age_Group", observed=True)["Transaction_Amount"].agg(["count", "sum", "mean"])
    log("Age group summary (count, total value, avg value):")
    for ag, row in age_group.iterrows():
        log(f"  {ag:<8} count={row['count']:>7,.0f}  total=Rs{row['sum']:,.0f}  avg=Rs{row['mean']:,.0f}")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].bar(age_group.index.astype(str), age_group["sum"], color=BLUE)
    axes[0].set_title("Total Transaction Value by Age Group")
    format_inr(axes[0])
    axes[0].grid(axis="y", linewidth=0.6)

    income_order = ["<3 LPA", "3-6 LPA", "6-10 LPA", "10-15 LPA", "15-25 LPA", "25+ LPA"]
    income_group = success.groupby("Income_Group")["Transaction_Amount"].mean().reindex(income_order)
    axes[1].bar(income_group.index, income_group.values, color=ORANGE)
    axes[1].set_title("Average Transaction Value by Income Group")
    format_inr(axes[1])
    plt.setp(axes[1].get_xticklabels(), rotation=30, ha="right")
    axes[1].grid(axis="y", linewidth=0.6)
    savefig(fig, "09_age_income_analysis.png")

    gender_amt = success.groupby("Gender")["Transaction_Amount"].agg(["count", "sum"])
    log("Gender summary:")
    for g, row in gender_amt.iterrows():
        log(f"  {g:<8} count={row['count']:>7,.0f}  total=Rs{row['sum']:,.0f}")

    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.bar(gender_amt.index, gender_amt["sum"], color=[BLUE, ORANGE, AQUA][:len(gender_amt)])
    ax.set_title("Total Transaction Value by Gender")
    format_inr(ax)
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "10_gender_analysis.png")

    # ------------------------------------------------------------------
    # Q15-Q16: Device & OS
    # ------------------------------------------------------------------
    section("9. DEVICE & OPERATING SYSTEM ANALYSIS")
    device = df["Device_Type"].value_counts()
    os_ = df["Operating_System"].value_counts()
    log("Device type distribution:")
    for d, v in device.items():
        log(f"  {d:<15} {v:,} ({v/len(df)*100:.1f}%)")
    log("Operating system distribution:")
    for o, v in os_.items():
        log(f"  {o:<15} {v:,} ({v/len(df)*100:.1f}%)")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    axes[0].bar(device.index, device.values, color=BLUE)
    axes[0].set_title("Transactions by Device Type")
    plt.setp(axes[0].get_xticklabels(), rotation=20, ha="right")
    axes[0].grid(axis="y", linewidth=0.6)
    axes[1].bar(os_.index, os_.values, color=ORANGE)
    axes[1].set_title("Transactions by Operating System")
    plt.setp(axes[1].get_xticklabels(), rotation=20, ha="right")
    axes[1].grid(axis="y", linewidth=0.6)
    savefig(fig, "11_device_os_analysis.png")

    # ------------------------------------------------------------------
    # Q17: Bank-wise
    # ------------------------------------------------------------------
    section("10. BANK-WISE ANALYSIS")
    bank_amt = success.groupby("Bank_Name")["Transaction_Amount"].sum().sort_values(ascending=False)
    log("Top 10 banks by transaction value:")
    for b, v in bank_amt.head(10).items():
        log(f"  {b:<25} Rs {v:,.0f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    top_banks = bank_amt.head(10).sort_values()
    ax.barh(top_banks.index, top_banks.values, color=BLUE)
    ax.set_title("Top 10 Banks by Transaction Value")
    format_inr(ax, axis="x")
    ax.grid(axis="x", linewidth=0.6)
    savefig(fig, "12_bank_wise_analysis.png")

    # ------------------------------------------------------------------
    # Q18-Q19: Cashback & reward trends
    # ------------------------------------------------------------------
    section("11. CASHBACK & REWARD TRENDS")
    cb_month = success.groupby("Month")["Cashback"].sum().reindex(month_order)
    rp_month = success.groupby("Month")["Reward_Points"].sum().reindex(month_order)
    log(f"Total cashback disbursed: Rs {success['Cashback'].sum():,.0f}")
    log(f"Total reward points issued: {success['Reward_Points'].sum():,.0f}")

    fig, ax1 = plt.subplots(figsize=(9, 4.5))
    ax1.bar(cb_month.index, cb_month.values, color=BLUE, alpha=0.85, label="Cashback (Rs)")
    ax1.set_ylabel("Cashback (Rs)", color=BLUE)
    ax1.set_title("Monthly Cashback Disbursed")
    format_inr(ax1)
    plt.setp(ax1.get_xticklabels(), rotation=40, ha="right")
    ax1.grid(axis="y", linewidth=0.6)
    savefig(fig, "13_cashback_trend.png")

    # ------------------------------------------------------------------
    # Q20-Q21: Fraud & failure trends
    # ------------------------------------------------------------------
    section("12. FRAUD & FAILURE TRENDS")
    fraud_rate = (df["Fraud_Flag"] == "Yes").mean() * 100
    fail_rate = (df["Transaction_Status"] == "Failed").mean() * 100
    success_rate = (df["Transaction_Status"] == "Success").mean() * 100
    log(f"Overall success rate:  {success_rate:.2f}%")
    log(f"Overall failure rate:  {fail_rate:.2f}%")
    log(f"Overall fraud rate:    {fraud_rate:.2f}%")

    status_by_month = df.groupby(["Month", "Transaction_Status"]).size().unstack(fill_value=0).reindex(month_order)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bottom = np.zeros(len(status_by_month))
    status_colors = {"Success": STATUS_GOOD, "Failed": STATUS_CRITICAL, "Pending": STATUS_WARNING}
    for status in ["Success", "Failed", "Pending"]:
        vals = status_by_month[status].values
        ax.bar(status_by_month.index, vals, bottom=bottom, label=status, color=status_colors[status])
        bottom += vals
    ax.set_title("Monthly Transaction Status Breakdown")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.25))
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "14_status_by_month.png")

    fail_reason = df[df["Transaction_Status"] == "Failed"]["Failure_Reason"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    fr = fail_reason.sort_values()
    ax.barh(fr.index, fr.values, color=STATUS_CRITICAL)
    ax.set_title("Failure Reasons — Frequency")
    ax.grid(axis="x", linewidth=0.6)
    savefig(fig, "15_failure_reasons.png")

    fraud_by_mode = df.groupby("Payment_Mode")["Fraud_Flag"].apply(lambda s: (s == "Yes").mean() * 100)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    fbm = fraud_by_mode.sort_values()
    ax.barh(fbm.index, fbm.values, color=VIOLET)
    ax.set_title("Fraud Rate (%) by Payment Mode")
    ax.set_xlabel("Fraud Rate (%)")
    ax.grid(axis="x", linewidth=0.6)
    savefig(fig, "16_fraud_rate_by_payment_mode.png")

    # ------------------------------------------------------------------
    # Q27-Q28: High-value customers & segmentation
    # ------------------------------------------------------------------
    section("13. CUSTOMER SEGMENTATION & HIGH-VALUE CUSTOMERS")
    cust_value = success.groupby("Customer_ID")["Transaction_Amount"].sum().sort_values(ascending=False)
    log(f"Total unique customers (successful txns): {cust_value.shape[0]:,}")
    log(f"Top 1% customer threshold: Rs {cust_value.quantile(0.99):,.0f}")
    log("Top 5 customers by spend:")
    for c, v in cust_value.head(5).items():
        log(f"  {c:<12} Rs {v:,.0f}")

    segment = df.groupby("Customer_Segment")["Transaction_ID"].count().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(segment.index, segment.values, color=CATEGORICAL[:len(segment)])
    ax.set_title("Transactions by Customer Segment")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "17_customer_segment.png")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.hist(cust_value.values, bins=60, color=BLUE, edgecolor=SURFACE, linewidth=0.3)
    ax.set_title("Customer Lifetime Spend Distribution (Highly Skewed — Pareto Pattern)")
    ax.set_xlabel("Total Spend (Rs)")
    ax.set_ylabel("Number of Customers")
    format_inr(ax, axis="x")
    ax.grid(axis="y", linewidth=0.6)
    savefig(fig, "18_customer_ltv_distribution.png")

    # Pareto check: what % of revenue from top 20% customers?
    n_top20 = int(len(cust_value) * 0.2)
    top20_share = cust_value.head(n_top20).sum() / cust_value.sum() * 100
    log(f"Revenue share from top 20% of customers: {top20_share:.1f}% "
        f"(classic Pareto/80-20 concentration check)")

    section("EDA COMPLETE")
    log(f"All charts saved to: {CHART_DIR}")

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"\nSummary report written to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
