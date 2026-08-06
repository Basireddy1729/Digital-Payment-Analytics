"""
FinTech Payment Transaction Analysis
Script: 01_generate_dataset.py

Purpose:
    Generates a realistic SYNTHETIC dataset of 100,000 Indian digital payment
    transactions for use in downstream cleaning, EDA, SQL, Power BI, and
    financial analysis work. No real customer or transaction data is used.

Design notes:
    - Uses numpy vectorized generation (not row-by-row loops) so 100k+ rows
      generate in a few seconds.
    - Builds in realistic seasonality (festive months, weekends), fraud
      patterns (small % of transactions, concentrated in certain conditions),
      and failure patterns (certain payment modes / networks fail more).
    - Fully reproducible via a fixed random seed.

Run:
    python Python/01_generate_dataset.py
Output:
    Dataset/fintech_transactions_raw.csv
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

# ----------------------------------------------------------------------
# 0. CONFIG
# ----------------------------------------------------------------------
SEED = 42
N_ROWS = 100_000
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "Dataset", "fintech_transactions_raw.csv")

rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------
# 1. REFERENCE / LOOKUP DATA (India-specific)
# ----------------------------------------------------------------------

INDIAN_BANKS = [
    "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank",
    "Punjab National Bank", "Bank of Baroda", "Kotak Mahindra Bank",
    "Canara Bank", "Union Bank of India", "IndusInd Bank",
    "Yes Bank", "IDFC First Bank", "Bank of India", "Central Bank of India",
    "Federal Bank",
]
# Rough market-share style weights (SBI/HDFC/ICICI dominate UPI/card volumes)
BANK_WEIGHTS = np.array([18, 14, 13, 10, 7, 6, 6, 5, 5, 4, 3, 3, 2, 2, 2], dtype=float)
BANK_WEIGHTS /= BANK_WEIGHTS.sum()

CITY_STATE = [
    ("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Nagpur", "Maharashtra"),
    ("Delhi", "Delhi"), ("Bengaluru", "Karnataka"), ("Mysuru", "Karnataka"),
    ("Hyderabad", "Telangana"), ("Warangal", "Telangana"),
    ("Chennai", "Tamil Nadu"), ("Coimbatore", "Tamil Nadu"),
    ("Kolkata", "West Bengal"), ("Siliguri", "West Bengal"),
    ("Ahmedabad", "Gujarat"), ("Surat", "Gujarat"), ("Vadodara", "Gujarat"),
    ("Jaipur", "Rajasthan"), ("Udaipur", "Rajasthan"),
    ("Lucknow", "Uttar Pradesh"), ("Kanpur", "Uttar Pradesh"), ("Noida", "Uttar Pradesh"),
    ("Chandigarh", "Punjab"), ("Ludhiana", "Punjab"),
    ("Bhopal", "Madhya Pradesh"), ("Indore", "Madhya Pradesh"),
    ("Patna", "Bihar"), ("Kochi", "Kerala"), ("Thiruvananthapuram", "Kerala"),
    ("Guwahati", "Assam"), ("Bhubaneswar", "Odisha"), ("Ranchi", "Jharkhand"),
]
CITY_WEIGHTS = np.array([
    12, 5, 2, 11, 10, 2, 8, 1, 7, 3, 6, 1, 4, 3, 2, 3, 1, 4, 2, 3,
    2, 2, 2, 2, 2, 2, 1, 1, 1, 1
], dtype=float)
CITY_WEIGHTS /= CITY_WEIGHTS.sum()

# Approximate lat/long per city (for Power BI map visuals)
CITY_COORDS = {
    "Mumbai": (19.0760, 72.8777), "Pune": (18.5204, 73.8567), "Nagpur": (21.1458, 79.0882),
    "Delhi": (28.7041, 77.1025), "Bengaluru": (12.9716, 77.5946), "Mysuru": (12.2958, 76.6394),
    "Hyderabad": (17.3850, 78.4867), "Warangal": (17.9689, 79.5941),
    "Chennai": (13.0827, 80.2707), "Coimbatore": (11.0168, 76.9558),
    "Kolkata": (22.5726, 88.3639), "Siliguri": (26.7271, 88.3953),
    "Ahmedabad": (23.0225, 72.5714), "Surat": (21.1702, 72.8311), "Vadodara": (22.3072, 73.1812),
    "Jaipur": (26.9124, 75.7873), "Udaipur": (24.5854, 73.7125),
    "Lucknow": (26.8467, 80.9462), "Kanpur": (26.4499, 80.3319), "Noida": (28.5355, 77.3910),
    "Chandigarh": (30.7333, 76.7794), "Ludhiana": (30.9010, 75.8573),
    "Bhopal": (23.2599, 77.4126), "Indore": (22.7196, 75.8577),
    "Patna": (25.5941, 85.1376), "Kochi": (9.9312, 76.2673), "Thiruvananthapuram": (8.5241, 76.9366),
    "Guwahati": (26.1445, 91.7362), "Bhubaneswar": (20.2961, 85.8245), "Ranchi": (23.3441, 85.3096),
}

MERCHANT_CATEGORY_MERCHANTS = {
    "E-commerce": ["Amazon India", "Flipkart", "Myntra", "Ajio", "Meesho"],
    "Food & Dining": ["Zomato", "Swiggy", "Domino's Pizza", "McDonald's India", "Barbeque Nation"],
    "Groceries": ["BigBasket", "Blinkit", "Zepto", "DMart", "JioMart"],
    "Travel": ["MakeMyTrip", "IRCTC", "Ola Cabs", "Uber India", "RedBus"],
    "Utilities": ["Tata Power", "Adani Electricity", "Airtel", "Jio", "BSNL"],
    "Entertainment": ["BookMyShow", "Netflix India", "Hotstar", "Spotify India", "PVR Cinemas"],
    "Healthcare": ["Apollo Pharmacy", "PharmEasy", "1mg", "Practo", "Netmeds"],
    "Fuel": ["Indian Oil", "HP Petrol Pump", "Bharat Petroleum", "Shell India", "Reliance Petrol"],
    "Fashion": ["Lifestyle", "Pantaloons", "Zara India", "H&M India", "Westside"],
    "Education": ["BYJU'S", "Unacademy", "upGrad", "Coursera India", "Vedantu"],
    "Financial Services": ["Paytm", "PhonePe", "Google Pay", "CRED", "Policybazaar"],
    "Electronics": ["Croma", "Reliance Digital", "Vijay Sales", "Apple Store India", "Samsung Store"],
}
MERCHANT_CATEGORIES = list(MERCHANT_CATEGORY_MERCHANTS.keys())
CATEGORY_WEIGHTS = np.array([16, 15, 10, 8, 9, 7, 6, 8, 6, 4, 7, 4], dtype=float)
CATEGORY_WEIGHTS /= CATEGORY_WEIGHTS.sum()

OCCUPATIONS = ["Salaried - Private", "Salaried - Government", "Self-Employed",
               "Business Owner", "Student", "Freelancer", "Retired", "Homemaker"]
OCCUPATION_WEIGHTS = np.array([32, 12, 15, 10, 12, 9, 5, 5], dtype=float)
OCCUPATION_WEIGHTS /= OCCUPATION_WEIGHTS.sum()

INCOME_GROUPS = ["<3 LPA", "3-6 LPA", "6-10 LPA", "10-15 LPA", "15-25 LPA", "25+ LPA"]
INCOME_WEIGHTS = np.array([15, 26, 24, 16, 12, 7], dtype=float)
INCOME_WEIGHTS /= INCOME_WEIGHTS.sum()

PAYMENT_MODES = ["UPI", "Debit Card", "Credit Card", "Net Banking", "Wallet"]
PAYMENT_MODE_WEIGHTS = np.array([58, 15, 13, 8, 6], dtype=float)
PAYMENT_MODE_WEIGHTS /= PAYMENT_MODE_WEIGHTS.sum()

DEVICE_TYPES = ["Mobile", "Desktop", "Tablet", "POS Terminal"]
DEVICE_WEIGHTS = np.array([72, 14, 6, 8], dtype=float)
DEVICE_WEIGHTS /= DEVICE_WEIGHTS.sum()

OS_BY_DEVICE = {
    "Mobile": (["Android", "iOS"], [78, 22]),
    "Desktop": (["Windows", "macOS", "Linux"], [80, 16, 4]),
    "Tablet": (["Android", "iOS"], [60, 40]),
    "POS Terminal": (["Embedded OS"], [100]),
}

NETWORK_TYPES = ["4G", "5G", "WiFi", "3G"]
NETWORK_WEIGHTS = np.array([42, 24, 30, 4], dtype=float)
NETWORK_WEIGHTS /= NETWORK_WEIGHTS.sum()

TRANSACTION_CHANNELS = ["Mobile App", "Web", "POS", "QR Code"]
CHANNEL_WEIGHTS = np.array([55, 15, 15, 15], dtype=float)
CHANNEL_WEIGHTS /= CHANNEL_WEIGHTS.sum()

CARD_TYPES = ["Visa Classic", "Visa Signature", "Mastercard World", "Mastercard Standard",
              "RuPay", "American Express"]
CARD_TYPE_WEIGHTS = np.array([20, 12, 15, 18, 25, 10], dtype=float)
CARD_TYPE_WEIGHTS /= CARD_TYPE_WEIGHTS.sum()

CUSTOMER_SEGMENTS = ["Premium", "Regular", "New", "Dormant-Reactivated"]
SEGMENT_WEIGHTS = np.array([12, 58, 22, 8], dtype=float)
SEGMENT_WEIGHTS /= SEGMENT_WEIGHTS.sum()

FAILURE_REASONS = [
    "Insufficient Balance", "Bank Server Down", "Incorrect PIN/OTP",
    "Network Issue", "Card Declined by Issuer", "Daily Limit Exceeded",
    "Merchant Server Timeout", "Transaction Timeout",
]

N_CUSTOMERS = 28_000  # repeat customers to allow behavioural / CLV analysis


def weighted_choice(rng, options, weights, size):
    return rng.choice(options, size=size, p=weights)


def main():
    print(f"Generating {N_ROWS:,} synthetic transactions (seed={SEED}) ...")

    # ------------------------------------------------------------------
    # 2. CUSTOMER MASTER (so the same customer can transact multiple times)
    # ------------------------------------------------------------------
    customer_ids = np.array([f"CUST{100000 + i}" for i in range(N_CUSTOMERS)])
    cust_age = rng.integers(18, 71, size=N_CUSTOMERS)
    cust_gender = weighted_choice(rng, ["Male", "Female", "Other"], [0.54, 0.44, 0.02], N_CUSTOMERS)
    cust_occupation = weighted_choice(rng, OCCUPATIONS, OCCUPATION_WEIGHTS, N_CUSTOMERS)
    cust_income = weighted_choice(rng, INCOME_GROUPS, INCOME_WEIGHTS, N_CUSTOMERS)
    cust_segment = weighted_choice(rng, CUSTOMER_SEGMENTS, SEGMENT_WEIGHTS, N_CUSTOMERS)
    city_idx = rng.choice(len(CITY_STATE), size=N_CUSTOMERS, p=CITY_WEIGHTS)
    cust_city = np.array([CITY_STATE[i][0] for i in city_idx])
    cust_state = np.array([CITY_STATE[i][1] for i in city_idx])
    cust_bank = weighted_choice(rng, INDIAN_BANKS, BANK_WEIGHTS, N_CUSTOMERS)
    cust_card_type = weighted_choice(rng, CARD_TYPES, CARD_TYPE_WEIGHTS, N_CUSTOMERS)

    credit_limit_map = {
        "<3 LPA": 50_000, "3-6 LPA": 100_000, "6-10 LPA": 200_000,
        "10-15 LPA": 350_000, "15-25 LPA": 600_000, "25+ LPA": 1_000_000,
    }
    base_limit = np.array([credit_limit_map[i] for i in cust_income], dtype=float)
    cust_credit_limit = np.round(base_limit * rng.uniform(0.6, 1.4, N_CUSTOMERS) / 1000) * 1000

    customers = pd.DataFrame({
        "Customer_ID": customer_ids, "Age": cust_age, "Gender": cust_gender,
        "Occupation": cust_occupation, "Income_Group": cust_income,
        "City": cust_city, "State": cust_state, "Bank_Name": cust_bank,
        "Card_Type": cust_card_type, "Customer_Segment": cust_segment,
        "Credit_Limit": cust_credit_limit,
    })

    # Not every customer transacts equally often -> Pareto-like distribution
    txn_weights = rng.pareto(a=2.0, size=N_CUSTOMERS) + 0.2
    txn_weights /= txn_weights.sum()
    cust_row_idx = rng.choice(N_CUSTOMERS, size=N_ROWS, p=txn_weights)
    txns = customers.iloc[cust_row_idx].reset_index(drop=True)

    # ------------------------------------------------------------------
    # 3. TRANSACTION-LEVEL FIELDS
    # ------------------------------------------------------------------
    txns.insert(0, "Transaction_ID", [f"TXN{1000000 + i}" for i in range(N_ROWS)])

    # --- Date/time with seasonality: more txns on weekends + festive months (Oct-Nov) & month-end
    total_days = (END_DATE - START_DATE).days + 1
    day_offsets = np.arange(total_days)
    dates = np.array([START_DATE + timedelta(days=int(d)) for d in day_offsets])
    weekday_arr = np.array([d.weekday() for d in dates])  # 0=Mon
    month_arr = np.array([d.month for d in dates])

    day_weight = np.ones(total_days)
    day_weight[weekday_arr >= 5] *= 1.35          # weekends busier
    day_weight[np.isin(month_arr, [10, 11])] *= 1.55  # Diwali / festive season
    day_weight[month_arr == 12] *= 1.20               # year-end shopping
    day_weight[np.isin(month_arr, [1, 2])] *= 0.90     # post-holiday lull
    day_of_month = np.array([d.day for d in dates])
    day_weight[day_of_month >= 28] *= 1.15             # salary/month-end bump
    day_weight /= day_weight.sum()

    chosen_day_idx = rng.choice(total_days, size=N_ROWS, p=day_weight)
    txn_dates = dates[chosen_day_idx]

    # Hour-of-day distribution: peaks at lunch (13h) and evening (19-21h)
    hour_bins = np.arange(24)
    hour_weight = np.array([
        0.5, 0.3, 0.2, 0.2, 0.3, 0.5, 1.0, 2.0, 3.0, 3.5, 4.0, 4.5,
        5.5, 6.0, 5.0, 4.0, 4.0, 4.5, 5.5, 6.5, 6.0, 5.0, 3.0, 1.5
    ], dtype=float)
    hour_weight /= hour_weight.sum()
    txn_hours = rng.choice(hour_bins, size=N_ROWS, p=hour_weight)
    txn_minutes = rng.integers(0, 60, size=N_ROWS)
    txn_seconds = rng.integers(0, 60, size=N_ROWS)

    txns["Transaction_Date"] = pd.to_datetime(txn_dates).date
    txns["Transaction_Time"] = [f"{h:02d}:{m:02d}:{s:02d}" for h, m, s in
                                 zip(txn_hours, txn_minutes, txn_seconds)]

    # --- Payment mode, device, os, network, channel
    txns["Payment_Mode"] = weighted_choice(rng, PAYMENT_MODES, PAYMENT_MODE_WEIGHTS, N_ROWS)
    txns["Device_Type"] = weighted_choice(rng, DEVICE_TYPES, DEVICE_WEIGHTS, N_ROWS)

    os_values = np.empty(N_ROWS, dtype=object)
    for dev in DEVICE_TYPES:
        mask = txns["Device_Type"] == dev
        opts, wts = OS_BY_DEVICE[dev]
        wts = np.array(wts, dtype=float); wts /= wts.sum()
        os_values[mask.values] = weighted_choice(rng, opts, wts, mask.sum())
    txns["Operating_System"] = os_values

    txns["Network_Type"] = weighted_choice(rng, NETWORK_TYPES, NETWORK_WEIGHTS, N_ROWS)
    txns["Transaction_Channel"] = weighted_choice(rng, TRANSACTION_CHANNELS, CHANNEL_WEIGHTS, N_ROWS)

    # --- Merchant / category
    cat_idx = rng.choice(len(MERCHANT_CATEGORIES), size=N_ROWS, p=CATEGORY_WEIGHTS)
    txns["Merchant_Category"] = [MERCHANT_CATEGORIES[i] for i in cat_idx]
    txns["Merchant"] = [
        rng.choice(MERCHANT_CATEGORY_MERCHANTS[cat]) for cat in txns["Merchant_Category"]
    ]
    # Merchant location: most real-world transactions are local/domestic (POS, QR, local
    # UPI merchants). Only e-commerce/travel categories, and a small random slice of other
    # categories, plausibly show a different state than the customer's own state — which is
    # exactly what makes "location mismatch" a meaningful fraud signal later.
    random_merch_city_idx = rng.choice(len(CITY_STATE), size=N_ROWS, p=CITY_WEIGHTS)
    random_merchant_city = np.array([CITY_STATE[i][0] for i in random_merch_city_idx])
    random_merchant_state = np.array([CITY_STATE[i][1] for i in random_merch_city_idx])

    is_remote_category = txns["Merchant_Category"].isin(["E-commerce", "Travel"]).values
    remote_prob = np.where(is_remote_category, 0.35, 0.04)
    is_remote_txn = rng.random(N_ROWS) < remote_prob

    txns["Merchant_City"] = np.where(is_remote_txn, random_merchant_city, txns["City"].values)
    txns["Merchant_State"] = np.where(is_remote_txn, random_merchant_state, txns["State"].values)

    # Lat/Long jitter around customer's city (used for map + fraud location-mismatch logic)
    lats, longs = [], []
    for city in txns["City"]:
        base_lat, base_lon = CITY_COORDS[city]
        lats.append(base_lat + rng.normal(0, 0.05))
        longs.append(base_lon + rng.normal(0, 0.05))
    txns["Latitude"] = np.round(lats, 6)
    txns["Longitude"] = np.round(longs, 6)

    # --- Transaction amount: category-driven lognormal distribution
    category_base_amount = {
        "E-commerce": 1800, "Food & Dining": 550, "Groceries": 900,
        "Travel": 3200, "Utilities": 1100, "Entertainment": 650,
        "Healthcare": 850, "Fuel": 1200, "Fashion": 2100,
        "Education": 4500, "Financial Services": 2500, "Electronics": 8500,
    }
    base_amt = txns["Merchant_Category"].map(category_base_amount).values
    lognorm_factor = rng.lognormal(mean=0.0, sigma=0.65, size=N_ROWS)
    amounts = base_amt * lognorm_factor
    amounts = np.clip(amounts, 49, 250_000)
    txns["Transaction_Amount"] = np.round(amounts, 2)

    # --- Transaction duration (seconds) - card/POS slower than UPI
    dur_base = txns["Payment_Mode"].map({
        "UPI": 6, "Wallet": 5, "Debit Card": 12, "Credit Card": 14, "Net Banking": 25
    }).values
    txns["Transaction_Duration"] = np.round(np.clip(rng.normal(dur_base, dur_base * 0.35), 2, 180), 1)

    # --- Transaction status & failure reason (~9% failure rate, mode-dependent)
    fail_prob_map = {"UPI": 0.06, "Wallet": 0.11, "Debit Card": 0.08,
                      "Credit Card": 0.07, "Net Banking": 0.13}
    fail_prob = txns["Payment_Mode"].map(fail_prob_map).values
    is_fail = rng.random(N_ROWS) < fail_prob
    status = np.where(is_fail, "Failed", "Success")
    # small % of pending
    pending_mask = (~is_fail) & (rng.random(N_ROWS) < 0.012)
    status[pending_mask] = "Pending"
    txns["Transaction_Status"] = status

    failure_reason = np.full(N_ROWS, "", dtype=object)
    fail_idx = np.where(status == "Failed")[0]
    failure_reason[fail_idx] = rng.choice(FAILURE_REASONS, size=len(fail_idx))
    txns["Failure_Reason"] = failure_reason

    # --- Fraud flag (~1.2%), correlated with: high amount, night hours, new segment,
    #     card-not-present, and location mismatch (now a meaningful minority signal
    #     since Merchant_State/City above is mostly local rather than fully random).
    is_location_mismatch = (txns["State"].values != txns["Merchant_State"].values)
    fraud_score = (
        0.35 * (txns["Transaction_Amount"] > 20000).astype(float)
        + 0.25 * (txn_hours < 5).astype(float)
        + 0.15 * (txns["Customer_Segment"] == "New").astype(float)
        + 0.15 * (txns["Transaction_Channel"] == "Web").astype(float)
        + 0.25 * is_location_mismatch.astype(float)
    )
    fraud_prob = 0.004 + 0.02 * fraud_score
    txns["Fraud_Flag"] = np.where(rng.random(N_ROWS) < fraud_prob, "Yes", "No")
    # Fraud transactions are far more likely to also be failed/declined
    forced_fail_idx = txns.index[(txns["Fraud_Flag"] == "Yes") & (rng.random(N_ROWS) < 0.4)]
    txns.loc[forced_fail_idx, "Transaction_Status"] = "Failed"
    txns.loc[forced_fail_idx, "Failure_Reason"] = "Card Declined by Issuer"

    # --- Cashback & reward points (only on successful txns)
    cashback_rate = txns["Payment_Mode"].map({
        "UPI": 0.005, "Wallet": 0.015, "Debit Card": 0.003,
        "Credit Card": 0.01, "Net Banking": 0.0
    }).values
    cashback = txns["Transaction_Amount"].values * cashback_rate * rng.uniform(0.5, 1.5, N_ROWS)
    cashback = np.where(txns["Transaction_Status"] == "Success", np.round(cashback, 2), 0.0)
    txns["Cashback"] = cashback
    reward_points = np.where(
        txns["Transaction_Status"] == "Success",
        np.round(txns["Transaction_Amount"].values / 100 * rng.uniform(0.5, 2.0, N_ROWS)),
        0
    )
    txns["Reward_Points"] = reward_points.astype(int)

    # --- Remaining credit limit (only meaningful for Credit Card txns)
    used_fraction = rng.uniform(0.05, 0.85, N_ROWS)
    txns["Remaining_Limit"] = np.where(
        txns["Payment_Mode"] == "Credit Card",
        np.round(txns["Credit_Limit"].values * (1 - used_fraction), 2),
        np.nan
    )

    # --- Derived calendar features
    txn_dt = pd.to_datetime(txns["Transaction_Date"])
    txns["Weekday"] = txn_dt.dt.day_name()
    txns["Month"] = txn_dt.dt.month_name()
    txns["Quarter"] = "Q" + txn_dt.dt.quarter.astype(str)
    txns["Year"] = txn_dt.dt.year

    # ------------------------------------------------------------------
    # 4. INJECT REALISTIC DATA-QUALITY ISSUES (to be handled in Step 2 - Cleaning)
    # ------------------------------------------------------------------
    # a) Missing values in a few non-critical columns
    for col, frac in [("Failure_Reason", 0.0), ("Occupation", 0.015),
                       ("Age", 0.01), ("Cashback", 0.005)]:
        if frac > 0:
            null_idx = rng.choice(N_ROWS, size=int(N_ROWS * frac), replace=False)
            txns.loc[null_idx, col] = np.nan

    # b) Duplicate rows (~0.3%) to simulate double-logging
    dup_idx = rng.choice(N_ROWS, size=int(N_ROWS * 0.003), replace=False)
    dup_rows = txns.loc[dup_idx]
    txns = pd.concat([txns, dup_rows], ignore_index=True)

    # c) Inconsistent text casing / whitespace in a subset of categorical fields
    messy_idx = rng.choice(len(txns), size=int(len(txns) * 0.02), replace=False)
    txns.loc[messy_idx, "Payment_Mode"] = txns.loc[messy_idx, "Payment_Mode"].str.lower()
    messy_idx2 = rng.choice(len(txns), size=int(len(txns) * 0.02), replace=False)
    txns.loc[messy_idx2, "City"] = " " + txns.loc[messy_idx2, "City"].astype(str) + "  "

    # d) A few negative / zero amount errors (data entry glitches)
    glitch_idx = rng.choice(len(txns), size=int(len(txns) * 0.001), replace=False)
    txns.loc[glitch_idx, "Transaction_Amount"] = -txns.loc[glitch_idx, "Transaction_Amount"]

    # e) A few extreme outliers
    outlier_idx = rng.choice(len(txns), size=int(len(txns) * 0.0008), replace=False)
    txns.loc[outlier_idx, "Transaction_Amount"] = txns.loc[outlier_idx, "Transaction_Amount"] * 50

    # f) Rapid-transaction (velocity) fraud bursts: pick ~300 seed rows and generate 3
    #    extra transactions each, same customer/date/hour, to create genuine >=4-in-an-hour
    #    velocity clusters for the fraud detection "rapid transactions" indicator (Step 7).
    #    Without this, independently-random transaction times almost never collide.
    n_bursts = 300
    seed_idx = rng.choice(len(txns), size=n_bursts, replace=False)
    burst_rows = []
    next_txn_num = 1000000 + N_ROWS + len(dup_rows) + 1
    for seed_i in seed_idx:
        base_row = txns.loc[seed_i]
        n_extra = rng.integers(3, 6)  # 3-5 extra -> 4-6 total in the hour
        for _ in range(n_extra):
            new_row = base_row.copy()
            new_row["Transaction_ID"] = f"TXN{next_txn_num}"
            next_txn_num += 1
            m = rng.integers(0, 60)
            s = rng.integers(0, 60)
            hh = int(base_row["Transaction_Time"].split(":")[0])
            new_row["Transaction_Time"] = f"{hh:02d}:{m:02d}:{s:02d}"
            new_row["Transaction_Amount"] = round(float(base_row["Transaction_Amount"]) * rng.uniform(0.7, 1.3), 2)
            new_row["Fraud_Flag"] = "Yes" if rng.random() < 0.5 else base_row["Fraud_Flag"]
            burst_rows.append(new_row)
    txns = pd.concat([txns, pd.DataFrame(burst_rows)], ignore_index=True)
    print(f"Injected {len(burst_rows):,} rapid-transaction burst rows across {n_bursts} velocity clusters.")

    # Shuffle final row order so injected duplicates aren't all at the tail
    txns = txns.sample(frac=1, random_state=SEED).reset_index(drop=True)

    # ------------------------------------------------------------------
    # 5. FINAL COLUMN ORDER (matches spec)
    # ------------------------------------------------------------------
    final_cols = [
        "Transaction_ID", "Transaction_Date", "Transaction_Time", "Customer_ID",
        "Age", "Gender", "Occupation", "Income_Group", "City", "State",
        "Bank_Name", "Payment_Mode", "Merchant", "Merchant_Category",
        "Transaction_Amount", "Transaction_Status", "Failure_Reason",
        "Device_Type", "Operating_System", "Network_Type", "Transaction_Channel",
        "Merchant_City", "Merchant_State", "Latitude", "Longitude", "Fraud_Flag",
        "Cashback", "Reward_Points", "Card_Type", "Credit_Limit", "Remaining_Limit",
        "Customer_Segment", "Transaction_Duration", "Weekday", "Month", "Quarter", "Year",
    ]
    txns = txns[final_cols]

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    txns.to_csv(OUTPUT_PATH, index=False)
    print(f"Done. Wrote {len(txns):,} rows to {OUTPUT_PATH}")
    print(txns.head(3).to_string())


if __name__ == "__main__":
    main()
