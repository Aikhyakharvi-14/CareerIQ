
import pandas as pd

df = pd.read_csv("data/raw/naukri_com-job_sample.csv")

# Relevant job-role keywords for CareerIQ
keywords = [
    "data scientist",
    "data analyst",
    "data engineer",
    "machine learning",
    "artificial intelligence",
    "ai engineer",
    "deep learning",
    "nlp",
    "business intelligence",
    "bi developer",
    "python developer",
    "sql developer",
    "big data",
    "analytics"
]

# Find job titles matching at least one keyword
pattern = "|".join(keywords)

relevant = df[
    df["jobtitle"].fillna("").str.contains(
        pattern, case=False, regex=True
    )
].copy()

print("\nINDIAN DATA SCIENCE JOB ANALYSIS")
print("-" * 45)

print("Total Indian job postings:", len(df))
print("Relevant job postings:", len(relevant))
print(
    "Percentage relevant:",
    round(len(relevant) / len(df) * 100, 2), "%"
)

print("\nTOP 30 RELEVANT JOB TITLES")
print(relevant["jobtitle"].value_counts().head(30).to_string())

print("\nJOB DESCRIPTION AVAILABILITY")
print(relevant["jobdescription"].notna().sum())

print("\nSKILLS AVAILABILITY")
print(relevant["skills"].notna().sum())

print("\nPOSTING DATE RANGE")
print(relevant["postdate"].min())
print(relevant["postdate"].max())
