import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== DUPLICATE INVOICE NUMBERS =====")
print(df["Invoice Number"].duplicated().sum())

print("\n===== EXPENSE CATEGORIES =====")
print(df["Expense Category"].value_counts(dropna=False))

print("\n===== DEPARTMENTS =====")
print(df["Department"].value_counts(dropna=False))

print("\n===== PAYMENT TERMS =====")
print(df["Payment Terms"].value_counts(dropna=False))

print("\n===== AMOUNT CONVERSION CHECK =====")
amount = df["Amount"].astype(str).str.replace(
    r"[^0-9.\-]", "", regex=True
)
print(pd.to_numeric(amount, errors="coerce").describe())

print("\n===== NEGATIVE AMOUNT COUNT =====")
print((pd.to_numeric(amount, errors="coerce") < 0).sum())
