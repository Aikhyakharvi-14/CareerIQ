
import pandas as pd
import spacy
from spacy.matcher import PhraseMatcher
from pathlib import Path
import re

print("\nCareerIQ GLOBAL NLP SKILL EXTRACTION")
print("=" * 50)

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

INPUT_FILE = Path("data/processed/careeriq_global_master.csv")

OUTPUT_SKILLS = Path(
    "data/processed/global_nlp_extracted_skills.csv"
)

OUTPUT_DATASET = Path(
    "data/processed/careeriq_global_nlp_dataset.csv"
)

# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Global dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

print("Global dataset loaded successfully!")
print("Total job postings:", len(df))

# Ensure description column exists
if "job_summary" not in df.columns:
    raise ValueError("Column 'job_summary' is missing.")

# --------------------------------------------------
# 3. LOAD SPACY
# --------------------------------------------------

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise RuntimeError(
        "spaCy model missing. Run: "
        "python -m spacy download en_core_web_sm"
    )

# --------------------------------------------------
# 4. TECHNICAL SKILL DICTIONARY
# --------------------------------------------------

SKILL_ALIASES = {
    "Python": ["python"],
    "SQL": ["sql", "structured query language"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "R Programming": ["r programming", "r language"],
    "JavaScript": ["javascript"],
    "Scala": ["scala"],
    "Go": ["golang", "go programming"],

    "Machine Learning": [
        "machine learning",
        "ml"
    ],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": [
        "artificial intelligence",
        "ai"
    ],
    "Natural Language Processing": [
        "natural language processing",
        "nlp"
    ],
    "Computer Vision": ["computer vision"],
    "Generative AI": [
        "generative ai",
        "gen ai",
        "genai"
    ],
    "Large Language Models": [
        "large language models",
        "large language model",
        "llm",
        "llms"
    ],

    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": [
        "scikit-learn",
        "sklearn"
    ],
    "Keras": ["keras"],
    "Hugging Face": ["hugging face"],

    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Seaborn": ["seaborn"],
    "Plotly": ["plotly"],

    "Tableau": ["tableau"],
    "Power BI": ["power bi", "powerbi"],
    "Microsoft Excel": ["excel", "microsoft excel"],

    "Apache Spark": ["apache spark", "spark"],
    "Hadoop": ["hadoop"],
    "Kafka": ["kafka"],
    "Airflow": ["airflow", "apache airflow"],

    "AWS": [
        "amazon web services",
        "aws"
    ],
    "Microsoft Azure": ["microsoft azure", "azure"],
    "Google Cloud": [
        "google cloud platform",
        "google cloud",
        "gcp"
    ],

    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "Git": ["git"],
    "GitHub": ["github"],

    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb"],
    "Snowflake": ["snowflake"],
    "Databricks": ["databricks"],

    "ETL": ["etl"],
    "Data Warehousing": [
        "data warehousing",
        "data warehouse"
    ],
    "Data Visualization": ["data visualization"],
    "Data Analysis": ["data analysis"],
    "Statistics": ["statistics", "statistical analysis"],
    "Microsoft SQL Server": [
        "sql server",
        "microsoft sql server"
    ],
    "Oracle": ["oracle database"]
}

# --------------------------------------------------
# 5. CREATE PHRASE MATCHER
# --------------------------------------------------

matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

for skill, aliases in SKILL_ALIASES.items():
    patterns = [
        nlp.make_doc(alias)
        for alias in aliases
    ]

    # Include the canonical skill name
    patterns.append(nlp.make_doc(skill))

    matcher.add(skill, patterns)

# --------------------------------------------------
# 6. SKILL EXTRACTION FUNCTION
# --------------------------------------------------

def extract_skills(text):

    if not isinstance(text, str) or not text.strip():
        return []

    doc = nlp.make_doc(text.lower())

    matches = matcher(doc)

    extracted = set()

    for match_id, start, end in matches:
        skill = nlp.vocab.strings[match_id]
        extracted.add(skill)

    return sorted(extracted)

# --------------------------------------------------
# 7. PROCESS JOB DESCRIPTIONS
# --------------------------------------------------

print("\nExtracting skills from job descriptions...")

descriptions = df["job_summary"].fillna("").astype(str)

extracted_skills = []

for index, description in enumerate(descriptions):

    skills = extract_skills(description)

    extracted_skills.append(skills)

    if (index + 1) % 1000 == 0:
        print(
            f"Processed {index + 1} / {len(df)} postings"
        )

# --------------------------------------------------
# 8. CREATE OUTPUT DATASET
# --------------------------------------------------

df["nlp_extracted_skills"] = extracted_skills

df["nlp_skill_count"] = df[
    "nlp_extracted_skills"
].apply(len)

# --------------------------------------------------
# 9. SAVE SKILL EXTRACTION RESULTS
# --------------------------------------------------

skills_df = df[
    [
        "job_link",
        "job_title",
        "company",
        "job_location",
        "search_country",
        "nlp_extracted_skills",
        "nlp_skill_count"
    ]
].copy()

# Convert lists to readable strings for CSV
skills_df["nlp_extracted_skills"] = (
    skills_df["nlp_extracted_skills"]
    .apply(lambda skills: ", ".join(skills))
)

OUTPUT_SKILLS.parent.mkdir(
    parents=True,
    exist_ok=True
)

skills_df.to_csv(
    OUTPUT_SKILLS,
    index=False
)

df["nlp_extracted_skills"] = (
    df["nlp_extracted_skills"]
    .apply(lambda skills: ", ".join(skills))
)

df.to_csv(
    OUTPUT_DATASET,
    index=False
)

# --------------------------------------------------
# 10. SUMMARY
# --------------------------------------------------

print("\nGLOBAL NLP SKILL EXTRACTION COMPLETED!")
print("=" * 50)

print("Total job postings processed:", len(df))

print(
    "Postings with extracted skills:",
    (df["nlp_skill_count"] > 0).sum()
)

print(
    "Total extracted skill mentions:",
    df["nlp_skill_count"].sum()
)

print("\nCOUNTRY-WISE POSTINGS")

print(
    df["search_country"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nTOP 20 EXTRACTED SKILLS")

all_skills = []

for skills in extracted_skills:
    all_skills.extend(skills)

skill_counts = (
    pd.Series(all_skills)
    .value_counts()
    .head(20)
)

print(skill_counts.to_string())

print("\nFILES SAVED SUCCESSFULLY:")
print(OUTPUT_SKILLS)
print(OUTPUT_DATASET)
