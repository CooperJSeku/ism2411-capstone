import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")

print("\n===== DATASET SIZE =====")
print(df.shape)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum().to_string())

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== DUPLICATE INVOICES =====")
print(df["Invoice Number"].duplicated().sum())

print("\n===== EXPENSE CATEGORIES =====")
print(df["Expense Category"].value_counts(dropna=False).to_string())

print("\n===== DEPARTMENTS =====")
print(df["Department"].value_counts(dropna=False).to_string())

print("\n===== AMOUNT EXAMPLES =====")
print(df["Amount"].head(15).to_string())

print("\n===== NEGATIVE AMOUNTS =====")
print(df[df["Amount"].astype(str).str.contains("-", na=False)]["Amount"].head(15))

print("\n===== EXTREME PAYMENT DAYS =====")
print(df[df["Days To Pay"] > 90][["Invoice Number", "Days To Pay"]].to_string(index=False))
