
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from collections import Counter

print("\nCareerIQ GLOBAL SKILL DEMAND ANALYSIS")
print("=" * 55)

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path(
    "data/processed/global_nlp_extracted_skills.csv"
)

OUTPUT_DIR = Path("data/processed")
REPORT_DIR = Path("reports")

OUTPUT_GLOBAL = OUTPUT_DIR / "global_skill_demand.csv"
OUTPUT_COUNTRY = OUTPUT_DIR / "country_skill_demand.csv"

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded successfully!")
print("Total job postings:", len(df))

required_columns = [
    "search_country",
    "nlp_extracted_skills"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

# --------------------------------------------------
# 3. CONVERT SKILL STRINGS INTO LISTS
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
# 4. GLOBAL SKILL DEMAND
# --------------------------------------------------

total_jobs = len(df)

skill_job_counts = Counter()

for skills in df["skills_list"]:
    # Count a skill only once per job
    skill_job_counts.update(set(skills))

global_results = pd.DataFrame(
    [
        {
            "skill": skill,
            "job_count": count,
            "demand_percentage": round(
                count / total_jobs * 100, 2
            )
        }
        for skill, count in skill_job_counts.items()
    ]
)

global_results = global_results.sort_values(
    "job_count",
    ascending=False
)

global_results.to_csv(
    OUTPUT_GLOBAL,
    index=False
)

# --------------------------------------------------
# 5. COUNTRY-WISE SKILL DEMAND
# --------------------------------------------------

country_results = []

for country, group in df.groupby(
    "search_country",
    dropna=False
):

    country_total = len(group)

    country_counts = Counter()

    for skills in group["skills_list"]:
        country_counts.update(set(skills))

    for skill, count in country_counts.items():

        country_results.append({
            "country": country,
            "skill": skill,
            "job_count": count,
            "total_jobs": country_total,
            "demand_percentage": round(
                count / country_total * 100, 2
            )
        })

country_df = pd.DataFrame(country_results)

country_df = country_df.sort_values(
    ["country", "job_count"],
    ascending=[True, False]
)

country_df.to_csv(
    OUTPUT_COUNTRY,
    index=False
)

# --------------------------------------------------
# 6. DISPLAY GLOBAL TOP 20 SKILLS
# --------------------------------------------------

print("\nTOP 20 GLOBAL IN-DEMAND SKILLS")
print("-" * 55)

print(
    global_results.head(20).to_string(index=False)
)

# --------------------------------------------------
# 7. DISPLAY COUNTRY-WISE TOP 10
# --------------------------------------------------

print("\nCOUNTRY-WISE TOP 10 SKILLS")
print("-" * 55)

for country in df["search_country"].dropna().unique():

    print(f"\n{country.upper()}")

    country_top = country_df[
        country_df["country"] == country
    ].head(10)

    print(country_top[
        ["skill", "job_count", "demand_percentage"]
    ].to_string(index=False))

# --------------------------------------------------
# 8. CREATE GLOBAL SKILL CHART
# --------------------------------------------------

REPORT_DIR.mkdir(parents=True, exist_ok=True)

top_20 = global_results.head(20).sort_values(
    "demand_percentage"
)

plt.figure(figsize=(12, 8))

plt.barh(
    top_20["skill"],
    top_20["demand_percentage"]
)

plt.xlabel("Job postings mentioning skill (%)")
plt.ylabel("Technical skill")
plt.title("Top 20 Global In-Demand Skills")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "global_skill_demand.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 9. CREATE COUNTRY COMPARISON CHART
# --------------------------------------------------

top_skills = global_results.head(10)["skill"].tolist()

comparison = country_df[
    country_df["skill"].isin(top_skills)
]

pivot = comparison.pivot_table(
    index="skill",
    columns="country",
    values="demand_percentage",
    fill_value=0
)

pivot.plot(
    kind="bar",
    figsize=(14, 8)
)

plt.ylabel("Job postings mentioning skill (%)")
plt.xlabel("Technical skill")
plt.title("Top 10 Skills: Country Comparison")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "country_skill_comparison.png",
    dpi=300
)

plt.close()

# --------------------------------------------------
# 10. SUMMARY
# --------------------------------------------------

print("\nGLOBAL SKILL ANALYSIS COMPLETED!")
print("=" * 55)

print("Total job postings:", total_jobs)
print("Countries analysed:", df["search_country"].nunique())
print("Unique extracted skills:", len(global_results))

print("\nCOUNTRY POSTING COUNTS")

print(
    df["search_country"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nOUTPUT FILES")
print(OUTPUT_GLOBAL)
print(OUTPUT_COUNTRY)

print("\nCHARTS")
print("reports/global_skill_demand.png")
print("reports/country_skill_comparison.png")
