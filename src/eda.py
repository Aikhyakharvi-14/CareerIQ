
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("CareerIQ EDA Started!")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "careeriq_master.csv"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

print("\nDataset Shape:", df.shape)

# Top job titles
print("\nTOP 15 JOB TITLES")
print(df["job_title"].value_counts().head(15))

# Top companies
print("\nTOP 10 COMPANIES")
print(df["company"].value_counts().head(10))

# Job levels
print("\nJOB LEVEL DISTRIBUTION")
print(df["job_level"].value_counts())

# Job types
print("\nJOB TYPE DISTRIBUTION")
print(df["job_type"].value_counts())

# Extract skills
skills = (
    df["job_skills"]
    .fillna("")
    .str.split(",")
    .explode()
    .str.strip()
)

skills = skills[skills != ""]

print("\nTOP 20 TECHNICAL SKILLS")
print(skills.value_counts().head(20))

# Plot top skills
plt.figure(figsize=(12, 7))
skills.value_counts().head(20).sort_values().plot(kind="barh")

plt.title("Top 20 Technical Skills in Job Postings")
plt.xlabel("Number of Job Postings")
plt.tight_layout()

plt.savefig(REPORT_DIR / "top_skills.png")
plt.close()

print("\nEDA COMPLETED SUCCESSFULLY!")
print("Chart saved inside reports folder.")
