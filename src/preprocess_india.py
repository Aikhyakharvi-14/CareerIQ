
import pandas as pd
import re
from pathlib import Path

print("CareerIQ India Dataset Preprocessing Started!")

# Load original Indian dataset
input_path = Path("data/raw/naukri_com-job_sample.csv")
output_path = Path("data/processed/careeriq_india.csv")

df = pd.read_csv(input_path)

# Relevant CareerIQ job roles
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

pattern = "|".join(re.escape(word) for word in keywords)

# Filter relevant job titles
india = df[
    df["jobtitle"].fillna("").str.contains(
        pattern, case=False, regex=True
    )
].copy()

# Remove duplicate records
india = india.drop_duplicates(subset=["uniq_id"])

# Convert dates
india["postdate"] = pd.to_datetime(
    india["postdate"], errors="coerce", utc=True
)

# Create CareerIQ-compatible dataset
india_clean = pd.DataFrame()

india_clean["job_link"] = "naukri:" + india["uniq_id"].astype(str)
india_clean["last_processed_time"] = None
india_clean["last_status"] = None
india_clean["got_summary"] = india["jobdescription"].notna()
india_clean["got_ner"] = False
india_clean["is_being_worked"] = False

india_clean["job_title"] = india["jobtitle"]
india_clean["company"] = india["company"]
india_clean["job_location"] = india["joblocation_address"]

india_clean["first_seen"] = india["postdate"].dt.strftime(
    "%Y-%m-%d"
)

india_clean["search_city"] = india["joblocation_address"]
india_clean["search_country"] = "India"
india_clean["search_position"] = india["jobtitle"]

india_clean["job_level"] = None
india_clean["job_type"] = None

india_clean["job_skills"] = india["skills"]
india_clean["job_summary"] = india["jobdescription"]

# Calculate description word count
india_clean["description_word_count"] = (
    india_clean["job_summary"]
    .fillna("")
    .str.split()
    .str.len()
)

# Convert skills into lists
india_clean["skills_list"] = (
    india_clean["job_skills"]
    .fillna("")
    .apply(
        lambda x: [
            skill.strip()
            for skill in re.split(r"[,;|]", x)
            if skill.strip()
        ]
    )
)

india_clean["skill_count"] = india_clean["skills_list"].str.len()

# Remove records without useful job descriptions
india_clean = india_clean[
    india_clean["job_summary"].notna()
    & (india_clean["job_summary"].str.strip() != "")
].copy()

# Save separately
output_path.parent.mkdir(parents=True, exist_ok=True)
india_clean.to_csv(output_path, index=False)

print("\nINDIA PREPROCESSING COMPLETED!")
print("-" * 45)
print("Relevant postings:", len(india_clean))
print("Countries:", india_clean["search_country"].unique())
print("Missing descriptions:", india_clean["job_summary"].isna().sum())
print("Missing skills:", india_clean["job_skills"].isna().sum())
print("Output saved to:", output_path)
