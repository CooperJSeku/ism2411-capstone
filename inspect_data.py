import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")

print("\n===== DATASET SHAPE =====")
print(df.shape)

print("\n===== FIRST 5 ROWS =====")
print(df.head())

print("\n===== DATASET INFORMATION =====")
df.info()

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DESCRIPTIVE STATISTICS =====")
print(df.describe(include="all"))

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== UNIQUE CATEGORY VALUES =====")
for col in df.select_dtypes(include="object").columns:
    print(f"\n{col}:")
    print(df[col].value_counts().head(20))
