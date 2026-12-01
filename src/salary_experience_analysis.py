
import pandas as pd
from pathlib import Path

# ==========================================
# CAREERIQ SALARY & EXPERIENCE DATA AUDIT
# ==========================================

DATA_PATH = Path(
    "data/processed/careeriq_global_master.csv"
)

print("\nCAREERIQ SALARY & EXPERIENCE AUDIT")
print("=" * 55)

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

df = pd.read_csv(DATA_PATH)

print("\nDATASET OVERVIEW")
print("Total records:", len(df))
print("Total columns:", len(df.columns))

# Identify possible salary and experience columns

salary_keywords = [
    "salary",
    "pay",
    "compensation",
    "wage",
    "income",
    "package"
]

experience_keywords = [
    "experience",
    "exp",
    "seniority",
    "job_level"
]

salary_columns = [
    col for col in df.columns
    if any(word in col.lower() for word in salary_keywords)
]

experience_columns = [
    col for col in df.columns
    if any(word in col.lower() for word in experience_keywords)
]

print("\nSALARY COLUMNS")

if salary_columns:
    for col in salary_columns:
        print(
            f"{col}: {df[col].notna().sum()} populated records"
        )
        print(df[col].dropna().head(5).to_list())
else:
    print("No salary-related columns found.")

print("\nEXPERIENCE COLUMNS")

if experience_columns:
    for col in experience_columns:
        print(
            f"{col}: {df[col].notna().sum()} populated records"
        )
        print(df[col].dropna().head(5).to_list())
else:
    print("No experience-related columns found.")

print("\nJOB LEVEL DISTRIBUTION")

if "job_level" in df.columns:
    print(
        df["job_level"]
        .fillna("Unknown")
        .value_counts()
        .to_string()
    )

print("\nCOUNTRY DISTRIBUTION")

if "search_country" in df.columns:
    print(
        df["search_country"]
        .fillna("Unknown")
        .value_counts()
        .to_string()
    )

print("\nAUDIT COMPLETED!")
print("=" * 55)
