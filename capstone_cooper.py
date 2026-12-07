"""
ISM2411 Capstone — Accounts Payable Ledger Analysis
Author: Cooper Sekulits
Date: December 2026

Business Questions:
1. Which expense categories account for the largest share of company spending?
2. Which vendors receive the most money?
3. Which payment terms have the highest rate of late payments?

AI Disclosure:
AI assistance was used to help develop and debug the Python code,
organize the analysis, and create visualizations.
"""

import os
import pandas as pd
import matplotlib.pyplot as plt

# ── 1. LOAD ────────────────────────────────────────────────

os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)

df = pd.read_csv("data/capstone_accounting.csv")

print("===== RAW DATA =====")
print("Raw shape:", df.shape)
print(df.head())
print("\nMissing values:")
print(df.isnull().sum())

# ── 2. CLEAN ───────────────────────────────────────────────

# Standardize column names for easier coding.
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Remove rows without invoice numbers because they cannot
# be reliably identified or tracked.
df = df.dropna(subset=["invoice_number"])

# Convert invoice dates into datetime format.
# Invalid dates become missing rather than causing errors.
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], errors="coerce", format="mixed"
)

# Remove dollar signs, commas, and other formatting characters.
# This also handles occasional dollar amounts with a mistyped
# character, such as $S150.62.
df["amount"] = pd.to_numeric(
    df["amount"].astype(str).str.replace(
        r"[^0-9.\-]", "", regex=True
    ),
    errors="coerce"
)

# Keep negative amounts because they may represent vendor credits
# or accounting adjustments rather than invalid transactions.

# Convert payment days to numeric values.
df["days_to_pay"] = pd.to_numeric(
    df["days_to_pay"], errors="coerce"
)

# The value 9999 is an impossible payment duration.
# Replace it with missing data so it does not distort averages.
df.loc[df["days_to_pay"] == 9999, "days_to_pay"] = float("nan")

# Remove other impossible negative payment durations.
df.loc[df["days_to_pay"] < 0, "days_to_pay"] = float("nan")

# Standardize text categories by removing spaces and fixing case.
for col in ["vendor", "expense_category", "department", "payment_terms"]:
    df[col] = df[col].astype("string").str.strip().str.title()

# Replace blank and missing department names with Unknown.
# This preserves invoices that still contain financial information.
df["department"] = df["department"].fillna("Unknown")

# Replace missing expense categories with Unknown.
df["expense_category"] = df["expense_category"].fillna("Unknown")

# Replace missing vendor names with Unknown.
df["vendor"] = df["vendor"].fillna("Unknown")

# Standardize known category spelling variations.
df["expense_category"] = df["expense_category"].replace({
    "Office Supplies ": "Office Supplies",
    "Offce Supplies": "Office Supplies",
    "Utilites": "Utilities",
    "Consultng": "Consulting"
})

# Remove exact duplicate invoice rows.
# Keeping one copy prevents the same transaction from being counted twice.
df = df.drop_duplicates()

print("\n===== CLEANING RESULTS =====")
print("Clean shape:", df.shape)
print("\nRemaining missing values:")
print(df.isnull().sum())

# ── 3. DERIVED COLUMNS ─────────────────────────────────────

# Calculate the expected payment period from the invoice terms.
df["expected_days"] = df["payment_terms"].map({
    "Net 15": 15,
    "Net 30": 30,
    "Net 60": 60
})

# A late payment occurs when actual payment days exceed
# the payment period agreed upon with the vendor.
df["late_payment"] = (
    df["days_to_pay"] > df["expected_days"]
)

# ── 4. DESCRIPTIVE SUMMARY ─────────────────────────────────

print("\n===== DESCRIPTIVE SUMMARY =====")
print(df.describe(include="all").to_string())

print("\nTotal invoice amount:")
print(f"${df['amount'].sum():,.2f}")

print("\nAverage invoice amount:")
print(f"${df['amount'].mean():,.2f}")

print("\nMedian invoice amount:")
print(f"${df['amount'].median():,.2f}")

# ── 5. BUSINESS QUESTION 1 ──────────────────────────────────
# Which expense categories account for the largest share
# of company spending?

category_spending = (
    df.dropna(subset=["amount"])
    .groupby("expense_category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

category_percent = (
    category_spending / category_spending.sum() * 100
)

print("\n===== QUESTION 1 =====")
print("Which expense categories account for the most spending?")
print(category_spending.to_string())
print("\nPercentage of net invoice amounts:")
print(category_percent.round(2).to_string())

plt.figure(figsize=(10, 6))
category_spending.sort_values().plot(kind="barh")

plt.title("Company Spending by Expense Category")
plt.xlabel("Net Invoice Amount ($)")
plt.ylabel("Expense Category")
plt.tight_layout()
plt.savefig("charts/chart1_expense_categories.png",
            dpi=150, bbox_inches="tight")
plt.close()

# Finding: The category with the highest net invoice amount
# represents the largest area of company spending.

# ── 6. BUSINESS QUESTION 2 ──────────────────────────────────
# Which vendors receive the most money?

vendor_spending = (
    df.dropna(subset=["amount"])
    .groupby("vendor")["amount"]
    .sum()
    .sort_values(ascending=False)
)

top_vendors = vendor_spending.head(10)

print("\n===== QUESTION 2 =====")
print("Which vendors receive the most money?")
print(top_vendors.to_string())

total_vendor_spending = vendor_spending.sum()

if total_vendor_spending != 0:
    top_vendor_share = (
        top_vendors.sum() / total_vendor_spending * 100
    )
    print(
        f"\nTop 10 vendors' share of net invoice amounts: "
        f"{top_vendor_share:.2f}%"
    )

plt.figure(figsize=(11, 6))
top_vendors.sort_values().plot(kind="barh")

plt.title("Top 10 Vendors by Invoice Amount")
plt.xlabel("Net Invoice Amount ($)")
plt.ylabel("Vendor")
plt.tight_layout()
plt.savefig("charts/chart2_top_vendors.png",
            dpi=150, bbox_inches="tight")
plt.close()

# Finding: The top vendors show where the company concentrates
# its spending and where vendor relationships are most important.

# ── 7. BUSINESS QUESTION 3 ──────────────────────────────────
# Which payment terms have the highest rate of late payments?

payment_data = df.dropna(
    subset=["days_to_pay", "expected_days"]
).copy()

late_summary = (
    payment_data.groupby("payment_terms")
    .agg(
        total_invoices=("invoice_number", "count"),
        late_invoices=("late_payment", "sum"),
        average_days=("days_to_pay", "mean")
    )
)

late_summary["late_rate"] = (
    late_summary["late_invoices"] /
    late_summary["total_invoices"] * 100
)

print("\n===== QUESTION 3 =====")
print("Which payment terms have the highest late payment rate?")
print(late_summary.round(2).to_string())

plt.figure(figsize=(9, 6))
late_summary["late_rate"].sort_values().plot(
    kind="bar"
)

plt.title("Late Payment Rate by Payment Terms")
plt.xlabel("Payment Terms")
plt.ylabel("Late Invoices (%)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/chart3_late_payments.png",
            dpi=150, bbox_inches="tight")
plt.close()

# Finding: Payment terms with the highest late payment rate
# may require better payment scheduling and cash flow monitoring.

# ── 8. SAVE CLEAN DATA ──────────────────────────────────────

df.to_csv("data/clean_data.csv", index=False)

print("\n===== CAPSTONE COMPLETE =====")
print("Clean data saved to data/clean_data.csv")
print("Charts saved in the charts folder.")
print("All three business questions have been analyzed.")
