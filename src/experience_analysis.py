
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


# ==========================================
# CAREERIQ EXPERIENCE ANALYSIS
# ==========================================

DATA_PATH = Path(
    "data/processed/careeriq_global_master.csv"
)

OUTPUT_PATH = Path(
    "data/processed/experience_analysis.csv"
)

REPORT_PATH = Path(
    "reports/experience_distribution.png"
)

print("\nCAREERIQ EXPERIENCE ANALYSIS")
print("=" * 50)


# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv(DATA_PATH)

df["job_level"] = (
    df["job_level"]
    .fillna("Unknown")
    .replace("", "Unknown")
)

print("Total job postings:", len(df))


# ==========================================
# 2. OVERALL EXPERIENCE DISTRIBUTION
# ==========================================

level_counts = (
    df["job_level"]
    .value_counts()
    .reset_index()
)

level_counts.columns = [
    "Job Level",
    "Job Count"
]

level_counts["Percentage"] = (
    level_counts["Job Count"]
    / len(df) * 100
).round(2)

print("\nOVERALL JOB LEVEL DISTRIBUTION")

print(
    level_counts.to_string(index=False)
)


# ==========================================
# 3. COUNTRY-WISE EXPERIENCE ANALYSIS
# ==========================================

country_analysis = pd.crosstab(
    df["search_country"],
    df["job_level"]
)

print("\nCOUNTRY-WISE JOB LEVEL DISTRIBUTION")

print(country_analysis.to_string())


# ==========================================
# 4. ROLE-WISE EXPERIENCE ANALYSIS
# ==========================================

def classify_role(title):

    title = str(title).lower()

    if "data scientist" in title:
        return "Data Scientist"

    elif (
        "data analyst" in title
        or "business analyst" in title
    ):
        return "Data Analyst"

    elif "data engineer" in title:
        return "Data Engineer"

    elif (
        "machine learning" in title
        or "ml engineer" in title
    ):
        return "ML Engineer"

    return "Other"


df["role_category"] = (
    df["job_title"]
    .fillna("")
    .apply(classify_role)
)

role_analysis = pd.crosstab(
    df["role_category"],
    df["job_level"]
)

print("\nROLE-WISE JOB LEVEL DISTRIBUTION")

print(role_analysis.to_string())


# ==========================================
# 5. SAVE RESULTS
# ==========================================

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

level_counts.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nResults saved:", OUTPUT_PATH)


# ==========================================
# 6. VISUALIZE DISTRIBUTION
# ==========================================

plt.figure(figsize=(10, 6))

plt.bar(
    level_counts["Job Level"],
    level_counts["Job Count"]
)

plt.title(
    "CareerIQ - Job Seniority Distribution"
)

plt.xlabel("Job Level")
plt.ylabel("Number of Job Postings")

plt.xticks(rotation=15)

plt.tight_layout()

REPORT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

plt.savefig(
    REPORT_PATH,
    dpi=300
)

plt.close()

print("Chart saved:", REPORT_PATH)


# ==========================================
# 7. FINAL SUMMARY
# ==========================================

print("\nEXPERIENCE ANALYSIS COMPLETED!")
print("=" * 50)
