"""
FinTech Payment Transaction Analysis
Script: 02_data_cleaning.py

Purpose:
    Cleans the raw synthetic transaction dataset and engineers analysis-ready
    features. This is the single source of truth that all downstream EDA,
    SQL loading, and Power BI work builds on.

Cleaning steps performed (in order):
    1. Load raw data & initial profiling
    2. Remove exact duplicate transactions
    3. Fix inconsistent text formatting (casing, whitespace)
    4. Correct invalid/incorrect values (negative amounts, impossible ages)
    5. Handle missing values (column-appropriate strategy)
    6. Treat outliers (IQR-based capping on Transaction_Amount)
    7. Datetime conversion & type enforcement
    8. Feature engineering (new analysis columns)
    9. Save cleaned dataset

Run:
    python Python/02_data_cleaning.py
Input:
    Dataset/fintech_transactions_raw.csv
Output:
    Dataset/fintech_transactions_clean.csv
"""

import os
import numpy as np
import pandas as pd

RAW_PATH = os.path.join(os.path.dirname(__file__), "..", "Dataset", "fintech_transactions_raw.csv")
CLEAN_PATH = os.path.join(os.path.dirname(__file__), "..", "Dataset", "fintech_transactions_clean.csv")


def load_data(path: str) -> pd.DataFrame:
    """Load the raw CSV and print an initial data-quality profile."""
    df = pd.read_csv(path)
    print(f"Loaded {len(df):,} rows, {df.shape[1]} columns")
    print("\n--- Missing values per column (top 10) ---")
    print(df.isna().sum().sort_values(ascending=False).head(10))
    print(f"\n--- Exact duplicate rows: {df.duplicated().sum():,} ---")
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Drop exact duplicate rows and duplicate Transaction_IDs (keep first)."""
    before = len(df)
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset="Transaction_ID", keep="first")
    print(f"Removed {before - len(df):,} duplicate rows -> {len(df):,} rows remain")
    return df.reset_index(drop=True)


def fix_text_formatting(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize casing/whitespace in categorical text columns."""
    text_cols = [
        "Gender", "Occupation", "Income_Group", "City", "State", "Bank_Name",
        "Payment_Mode", "Merchant", "Merchant_Category", "Transaction_Status",
        "Failure_Reason", "Device_Type", "Operating_System", "Network_Type",
        "Transaction_Channel", "Merchant_City", "Merchant_State", "Fraud_Flag",
        "Card_Type", "Customer_Segment", "Weekday", "Month", "Quarter",
    ]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "": np.nan})

    # Title-case fields that had inconsistent casing injected (e.g. "upi" vs "UPI").
    # Match case-insensitively so "upi"/"Upi"/"UPI" all collapse to one category.
    is_upi = df["Payment_Mode"].str.lower() == "upi"
    df["Payment_Mode"] = np.where(is_upi, "UPI", df["Payment_Mode"].str.title())
    df["City"] = df["City"].str.title()
    print("Standardized text formatting (trim whitespace, consistent case).")
    return df


def fix_incorrect_values(df: pd.DataFrame) -> pd.DataFrame:
    """Correct logically invalid values."""
    # Negative amounts are data-entry glitches -> take absolute value
    neg_mask = df["Transaction_Amount"] < 0
    print(f"Fixing {neg_mask.sum():,} negative Transaction_Amount values (taking absolute value).")
    df.loc[neg_mask, "Transaction_Amount"] = df.loc[neg_mask, "Transaction_Amount"].abs()

    # Zero-amount transactions are invalid for a payment record -> drop
    zero_mask = df["Transaction_Amount"] == 0
    if zero_mask.sum():
        print(f"Dropping {zero_mask.sum():,} zero-amount transactions (invalid).")
        df = df.loc[~zero_mask]

    # Age must be realistic for a banked adult (18-90); clip rather than drop to preserve volume
    invalid_age = ~df["Age"].between(18, 90) & df["Age"].notna()
    print(f"Clipping {invalid_age.sum():,} out-of-range Age values to [18, 90].")
    df["Age"] = df["Age"].clip(lower=18, upper=90)

    # Transaction_Status must be one of the 3 valid states
    valid_status = {"Success", "Failed", "Pending"}
    bad_status = ~df["Transaction_Status"].isin(valid_status)
    if bad_status.sum():
        print(f"Dropping {bad_status.sum():,} rows with invalid Transaction_Status.")
        df = df.loc[~bad_status]

    return df.reset_index(drop=True)


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Column-appropriate missing value treatment."""
    # Failure_Reason is legitimately blank for Success/Pending transactions
    df["Failure_Reason"] = df["Failure_Reason"].fillna("Not Applicable")

    # Age: impute with median age within the same Occupation group (more accurate than global median)
    df["Age"] = df.groupby("Occupation")["Age"].transform(lambda s: s.fillna(s.median()))
    df["Age"] = df["Age"].fillna(df["Age"].median())  # safety net for any remaining nulls

    # Occupation: impute with mode ("Salaried - Private" is the largest segment)
    df["Occupation"] = df["Occupation"].fillna(df["Occupation"].mode()[0])

    # Cashback: missing means no cashback earned on that transaction
    df["Cashback"] = df["Cashback"].fillna(0.0)

    # Remaining_Limit is legitimately NaN for non-credit-card transactions -> leave as NaN
    # (explicitly documented, not an error)

    remaining_na = df.isna().sum().sum() - df["Remaining_Limit"].isna().sum()
    print(f"Missing values handled. Remaining unexpected NaNs (excl. Remaining_Limit): {remaining_na}")
    return df


def treat_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cap extreme Transaction_Amount outliers using the IQR method, computed
    PER merchant category (a ₹50,000 Electronics purchase is normal; a
    ₹50,000 Food & Dining purchase is not) rather than a single global cap.
    """
    def cap_group(group: pd.Series) -> pd.Series:
        q1, q3 = group.quantile(0.25), group.quantile(0.75)
        iqr = q3 - q1
        upper = q3 + 3 * iqr  # 3x IQR = conservative cap, preserves legitimate high-value txns
        lower = max(q1 - 3 * iqr, 0)
        return group.clip(lower=lower, upper=upper)

    before_max = df["Transaction_Amount"].max()
    df["Transaction_Amount"] = df.groupby("Merchant_Category")["Transaction_Amount"].transform(cap_group)
    after_max = df["Transaction_Amount"].max()
    print(f"Outlier capping: max Transaction_Amount {before_max:,.0f} -> {after_max:,.0f}")
    return df


def convert_datetime(df: pd.DataFrame) -> pd.DataFrame:
    """Enforce proper datetime dtypes and rebuild a single timestamp column."""
    df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], errors="coerce")
    df["Transaction_DateTime"] = pd.to_datetime(
        df["Transaction_Date"].dt.strftime("%Y-%m-%d") + " " + df["Transaction_Time"],
        errors="coerce"
    )
    bad_dates = df["Transaction_Date"].isna().sum()
    if bad_dates:
        print(f"Dropping {bad_dates} rows with unparseable dates.")
        df = df.loc[df["Transaction_Date"].notna()]
    print("Converted Transaction_Date/Time to proper datetime dtypes.")
    return df.reset_index(drop=True)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add analysis-ready derived columns used throughout EDA/SQL/Power BI."""
    df["Transaction_Hour"] = pd.to_datetime(df["Transaction_Time"], format="%H:%M:%S").dt.hour

    def hour_bucket(h):
        if 5 <= h < 12: return "Morning"
        if 12 <= h < 17: return "Afternoon"
        if 17 <= h < 21: return "Evening"
        return "Night"
    df["Time_of_Day"] = df["Transaction_Hour"].apply(hour_bucket)

    df["Is_Weekend"] = df["Weekday"].isin(["Saturday", "Sunday"])

    age_bins = [17, 25, 35, 45, 55, 90]
    age_labels = ["18-25", "26-35", "36-45", "46-55", "56+"]
    df["Age_Group"] = pd.cut(df["Age"], bins=age_bins, labels=age_labels)

    amt_bins = [0, 500, 2000, 10000, 50000, np.inf]
    amt_labels = ["Micro (<500)", "Small (500-2K)", "Medium (2K-10K)",
                  "Large (10K-50K)", "Very Large (50K+)"]
    df["Amount_Tier"] = pd.cut(df["Transaction_Amount"], bins=amt_bins, labels=amt_labels)

    df["Is_Domestic_Merchant"] = df["State"] == df["Merchant_State"]

    df["Credit_Utilization_Pct"] = np.where(
        df["Payment_Mode"] == "Credit Card",
        np.round((1 - df["Remaining_Limit"] / df["Credit_Limit"]) * 100, 2),
        np.nan
    )

    df["Net_Value"] = df["Transaction_Amount"] - df["Cashback"]

    df["Is_High_Risk_Hour"] = df["Transaction_Hour"].between(0, 4)

    print("Feature engineering complete: added Transaction_Hour, Time_of_Day, Is_Weekend, "
          "Age_Group, Amount_Tier, Is_Domestic_Merchant, Credit_Utilization_Pct, Net_Value, "
          "Is_High_Risk_Hour.")
    return df


def final_validation(df: pd.DataFrame) -> pd.DataFrame:
    """Sanity checks before saving."""
    assert df["Transaction_ID"].is_unique, "Transaction_ID must be unique after cleaning!"
    assert (df["Transaction_Amount"] > 0).all(), "Transaction_Amount must be positive!"
    assert df["Transaction_Date"].notna().all(), "No missing dates allowed!"
    print("Final validation checks passed.")
    return df


def main():
    df = load_data(RAW_PATH)
    df = remove_duplicates(df)
    df = fix_text_formatting(df)
    df = fix_incorrect_values(df)
    df = handle_missing_values(df)
    df = treat_outliers(df)
    df = convert_datetime(df)
    df = engineer_features(df)
    df = final_validation(df)

    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    print(f"\nCleaned dataset saved: {CLEAN_PATH}")
    print(f"Final shape: {df.shape[0]:,} rows x {df.shape[1]} columns")


if __name__ == "__main__":
    main()
