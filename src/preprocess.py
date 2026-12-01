
import pandas as pd
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output folders
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load the three datasets
print("Loading datasets...")

postings = pd.read_csv(RAW_DIR / "job_postings.csv")
skills = pd.read_csv(RAW_DIR / "job_skills.csv")
summaries = pd.read_csv(RAW_DIR / "job_summary.csv")

print("All datasets loaded successfully!")

# Check required columns
required = {
    "postings": {"job_link", "job_title"},
    "skills": {"job_link", "job_skills"},
    "summaries": {"job_link", "job_summary"}
}

for name, df in [
    ("postings", postings),
    ("skills", skills),
    ("summaries", summaries)
]:
    missing = required[name] - set(df.columns)
    if missing:
        raise ValueError(f"{name} is missing columns: {missing}")

# Remove duplicate job links before merging
postings = postings.drop_duplicates(subset="job_link")
skills = skills.drop_duplicates(subset="job_link")
summaries = summaries.drop_duplicates(subset="job_link")

# Merge all three datasets
print("Merging datasets...")

df = postings.merge(
    skills,
    on="job_link",
    how="left",
    validate="one_to_one"
)

df = df.merge(
    summaries,
    on="job_link",
    how="left",
    validate="one_to_one"
)

# Clean text columns
text_columns = [
    "job_title",
    "company",
    "job_location",
    "job_skills",
    "job_summary"
]

for column in text_columns:
    df[column] = df[column].fillna("").astype(str)
    df[column] = df[column].str.replace(r"\s+", " ", regex=True).str.strip()

# Convert dates
df["first_seen"] = pd.to_datetime(
    df["first_seen"],
    errors="coerce"
)

# Create useful analysis columns
df["description_word_count"] = (
    df["job_summary"].str.split().str.len()
)

df["skills_list"] = df["job_skills"].apply(
    lambda x: [skill.strip() for skill in x.split(",") if skill.strip()]
)

df["skill_count"] = df["skills_list"].apply(len)

# Save master dataset
output_file = PROCESSED_DIR / "careeriq_master.csv"

df.to_csv(output_file, index=False, encoding="utf-8-sig")

# Display results
print("\nPREPROCESSING COMPLETED!")
print("--------------------------------")
print("Total job postings:", len(df))
print("Total columns:", len(df.columns))
print("Missing job summaries:", (df["job_summary"] == "").sum())
print("Missing skill entries:", (df["job_skills"] == "").sum())
print("Output saved to:", output_file)

print("\nDataset preview:")
print(df[[
    "job_title",
    "company",
    "job_skills",
    "description_word_count",
    "skill_count"
]].head())
