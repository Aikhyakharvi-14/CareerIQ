
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from collections import Counter

print("\nCareerIQ GLOBAL JOB ROLE COMPARISON")
print("=" * 55)

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/careeriq_global_nlp_dataset.csv"
)

OUTPUT_FILE = Path(
    "data/processed/global_role_skill_comparison.csv"
)

REPORT_DIR = Path("reports")

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"File not found: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded:", len(df), "job postings")

# --------------------------------------------------
# 3. CLASSIFY JOB ROLES
# --------------------------------------------------

def classify_role(title):

    title = str(title).lower()

    if "data analyst" in title or "business analyst" in title:
        return "Data Analyst"

    elif "data scientist" in title:
        return "Data Scientist"

    elif "machine learning" in title or "ml engineer" in title:
        return "ML Engineer"

    elif "data engineer" in title:
        return "Data Engineer"

    return "Other"


df["role_category"] = df["job_title"].apply(classify_role)

# --------------------------------------------------
# 4. PARSE EXTRACTED SKILLS
# --------------------------------------------------

def parse_skills(value):

    if pd.isna(value) or not str(value).strip():
        return []

    return [
        skill.strip()
        for skill in str(value).split(",")
        if skill.strip()
    ]


df["skills_list"] = df[
    "nlp_extracted_skills"
].apply(parse_skills)

# --------------------------------------------------
# 5. FILTER TARGET ROLES
# --------------------------------------------------

target_roles = [
    "Data Analyst",
    "Data Scientist",
    "Data Engineer",
    "ML Engineer"
]

role_df = df[
    df["role_category"].isin(target_roles)
].copy()

print("\nJOB POSTINGS BY ROLE")
print(
    role_df["role_category"]
    .value_counts()
    .to_string()
)

# --------------------------------------------------
# 6. ROLE-WISE SKILL DEMAND
# --------------------------------------------------

results = []

for role in target_roles:

    group = role_df[
        role_df["role_category"] == role
    ]

    total_jobs = len(group)

    if total_jobs == 0:
        continue

    skill_counts = Counter()

    for skills in group["skills_list"]:
        skill_counts.update(set(skills))

    for skill, count in skill_counts.items():

        results.append({
            "role": role,
            "skill": skill,
            "job_count": count,
            "total_jobs": total_jobs,
            "demand_percentage": round(
                count / total_jobs * 100, 2
            )
        })


comparison_df = pd.DataFrame(results)

comparison_df = comparison_df.sort_values(
    ["role", "job_count"],
    ascending=[True, False]
)

comparison_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# 7. COUNTRY-WISE ROLE COMPARISON
# --------------------------------------------------

country_results = []

for (country, role), group in role_df.groupby(
    ["search_country", "role_category"]
):

    total_jobs = len(group)

    skill_counts = Counter()

    for skills in group["skills_list"]:
        skill_counts.update(set(skills))

    for skill, count in skill_counts.items():

        country_results.append({
            "country": country,
            "role": role,
            "skill": skill,
            "job_count": count,
            "total_jobs": total_jobs,
            "demand_percentage": round(
                count / total_jobs * 100, 2
            )
        })


country_role_df = pd.DataFrame(country_results)

country_role_df.to_csv(
    "data/processed/country_role_skill_comparison.csv",
    index=False
)

# --------------------------------------------------
# 8. DISPLAY TOP 10 SKILLS FOR EACH ROLE
# --------------------------------------------------

print("\nTOP 10 SKILLS BY JOB ROLE")
print("-" * 55)

for role in target_roles:

    print(f"\n{role.upper()}")

    top = comparison_df[
        comparison_df["role"] == role
    ].head(10)

    print(
        top[
            ["skill", "job_count", "demand_percentage"]
        ].to_string(index=False)
    )

# --------------------------------------------------
# 9. CREATE ROLE COMPARISON CHART
# --------------------------------------------------

REPORT_DIR.mkdir(parents=True, exist_ok=True)

top_skills = (
    comparison_df.groupby("skill")["job_count"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .index
)

pivot = comparison_df[
    comparison_df["skill"].isin(top_skills)
].pivot_table(
    index="skill",
    columns="role",
    values="demand_percentage",
    fill_value=0
)

pivot.plot(
    kind="bar",
    figsize=(14, 8)
)

plt.title("Global Skill Demand by Job Role")
plt.xlabel("Technical Skills")
plt.ylabel("Job Postings Mentioning Skill (%)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "global_role_skill_comparison.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 10. SUMMARY
# --------------------------------------------------

print("\nGLOBAL ROLE COMPARISON COMPLETED!")
print("=" * 55)

print("Total relevant job postings:", len(role_df))
print("Countries represented:", role_df["search_country"].nunique())

print("\nCOUNTRY-WISE ROLE COUNTS")

print(
    role_df.groupby(
        ["search_country", "role_category"]
    ).size().to_string()
)

print("\nOUTPUT FILES")
print(OUTPUT_FILE)
print("data/processed/country_role_skill_comparison.csv")
print("reports/global_role_skill_comparison.png")
