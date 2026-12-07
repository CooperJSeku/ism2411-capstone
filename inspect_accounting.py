import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")

print("\n===== DATASET SIZE =====")
print(df.shape)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== DUPLICATE INVOICE NUMBERS =====")
print(df["Invoice Number"].duplicated().sum())

print("\n===== EXPENSE CATEGORIES =====")
print(df["Expense Category"].value_counts(dropna=False).to_string())

print("\n===== DEPARTMENTS =====")
print(df["Department"].value_counts(dropna=False).to_string())

print("\n===== PAYMENT TERMS =====")
print(df["Payment Terms"].value_counts(dropna=False).to_string())

print("\n===== AMOUNT EXAMPLES =====")
print(df["Amount"].head(10).to_string())

print("\n===== DAYS TO PAY SUMMARY =====")
print(df["Days To Pay"].describe())

print("\n===== INVOICE DATE EXAMPLES =====")
print(df["Invoice Date"].value_counts().head(15).to_string())
