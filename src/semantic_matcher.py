
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd
from sentence_transformers import SentenceTransformer, util


# ---------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

ROLE_DATA_PATH = (
    BASE_DIR / "data" / "processed" /
    "role_skill_comparison.csv"
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Semantic similarity threshold
SIMILARITY_THRESHOLD = 0.45


# ---------------------------------------------
# SKILL ALIASES
# ---------------------------------------------


SKILL_ALIASES = {
    "excel": [
        "excel",
        "ms excel",
        "microsoft excel"
    ],
    "power bi": [
        "power bi",
        "powerbi",
        "microsoft power bi"
    ],
    "tableau": [
        "tableau"
    ],
    "sql": [
        "sql",
        "ms sql",
        "microsoft sql",
        "structured query language"
    ],
    "python": [
        "python",
        "python programming"
    ],
    "machine learning": [
        "machine learning",
        "ml"
    ],
    "artificial intelligence": [
        "artificial intelligence",
        "ai"
    ],
    "microsoft azure": [
        "azure",
        "microsoft azure"
    ],
    "aws": [
        "aws",
        "amazon web services"
    ],
    "apache spark": [
        "spark",
        "apache spark"
    ],
    "data visualization": [
        "data visualization",
        "data visualisation"
    ],
    "data warehousing": [
        "data warehousing",
        "data warehouse"
    ],
    "natural language processing": [
        "nlp",
        "natural language processing"
    ],
    "deep learning": [
        "deep learning"
    ],
    "java": [
        "java"
    ],
    "snowflake": [
        "snowflake"
    ],
    "etl": [
        "etl",
        "extract transform load",
        "extract, transform and load"
    ]
}


# ---------------------------------------------
# LOAD SENTENCE TRANSFORMER MODEL
# ---------------------------------------------

@lru_cache(maxsize=1)
def load_semantic_model():

    return SentenceTransformer(MODEL_NAME)


# ---------------------------------------------
# NORMALIZE TEXT
# ---------------------------------------------

def normalize_text(text):

    text = str(text).lower()

    text = re.sub(
        r"[^a-z0-9+#.]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ---------------------------------------------
# EXACT SKILL MATCHING
# ---------------------------------------------

def find_exact_skill(skill, resume_text, extracted_skills):

    normalized_skill = normalize_text(skill)

    normalized_extracted = {
        normalize_text(item)
        for item in extracted_skills
    }

    if normalized_skill in normalized_extracted:
        return True

    aliases = SKILL_ALIASES.get(
        normalized_skill,
        [normalized_skill]
    )

    normalized_resume = normalize_text(resume_text)

    for alias in aliases:

        alias = normalize_text(alias)

        if alias in normalized_extracted:
            return True

        pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"

        if re.search(pattern, normalized_resume):
            return True

    return False


# ---------------------------------------------
# SPLIT RESUME INTO SENTENCES
# ---------------------------------------------

def split_resume_into_sentences(text):

    parts = re.split(
        r"[\n.!?;]+",
        text
    )

    sentences = [
        part.strip()
        for part in parts
        if len(part.strip().split()) >= 2
    ]

    return sentences


# ---------------------------------------------
# SEMANTIC RESUME MATCHING
# ---------------------------------------------

def semantic_match_resume(
    full_text,
    selected_role,
    extracted_skills=None,
    threshold=SIMILARITY_THRESHOLD
):

    if not full_text or not full_text.strip():

        raise ValueError(
            "Resume text is empty."
        )

    if not ROLE_DATA_PATH.exists():

        raise FileNotFoundError(
            f"Role comparison dataset not found: {ROLE_DATA_PATH}"
        )

    if extracted_skills is None:
        extracted_skills = []

    # Load role comparison dataset
    df = pd.read_csv(ROLE_DATA_PATH)

    required_columns = {
        "job_role",
        "skill",
        "demand_percentage"
    }

    if not required_columns.issubset(df.columns):

        raise ValueError(
            "role_skill_comparison.csv is missing required columns."
        )

    # Select target role
    role_data = df[
        df["job_role"].astype(str).str.lower()
        == selected_role.lower()
    ].copy()

    if role_data.empty:

        raise ValueError(
            f"No job market data found for {selected_role}."
        )

    role_data["demand_percentage"] = pd.to_numeric(
        role_data["demand_percentage"],
        errors="coerce"
    )

    role_data = role_data.dropna(
        subset=["skill", "demand_percentage"]
    )

    role_data = role_data.sort_values(
        "demand_percentage",
        ascending=False
    ).head(15)

    required_skills = role_data["skill"].astype(str).tolist()

    resume_sentences = split_resume_into_sentences(full_text)

    if not resume_sentences:

        raise ValueError(
            "No meaningful resume sentences were detected."
        )

    # Load model
    model = load_semantic_model()

    # Generate embeddings
    resume_embeddings = model.encode(
        resume_sentences,
        convert_to_tensor=True
    )

    skill_embeddings = model.encode(
        required_skills,
        convert_to_tensor=True
    )

    similarity_matrix = util.cos_sim(
        skill_embeddings,
        resume_embeddings
    )

    results = []

    # Evaluate every required skill
    for index, skill in enumerate(required_skills):

        best_index = int(
            similarity_matrix[index].argmax().item()
        )

        semantic_score = float(
            similarity_matrix[index][best_index].item()
        )

        evidence = resume_sentences[best_index]

        exact_match = find_exact_skill(
            skill,
            full_text,
            extracted_skills
        )

        semantic_match = semantic_score >= threshold

        # Exact match takes priority.
        # Semantic matches are reported separately.
        matched = exact_match or semantic_match

        if exact_match:
            match_type = "Exact Match"

        elif semantic_match:
            match_type = "Semantic Match"

        else:
            match_type = "No Match"

        results.append({

            "skill": skill,

            "similarity_score": round(
                semantic_score * 100,
                2
            ),

            "exact_match": exact_match,

            "semantic_match": semantic_match,

            "matched": matched,

            "match_type": match_type,

            "evidence": evidence

        })

    matched_skills = [
        item["skill"]
        for item in results
        if item["matched"]
    ]

    missing_skills = [
        item["skill"]
        for item in results
        if not item["matched"]
    ]

    exact_matched_skills = [
        item["skill"]
        for item in results
        if item["exact_match"]
    ]

    semantic_only_skills = [
        item["skill"]
        for item in results
        if item["semantic_match"]
        and not item["exact_match"]
    ]

    total = len(required_skills)

    match_percentage = (
        len(matched_skills) / total * 100
        if total else 0
    )

    return {

        "role": selected_role,

        "total_required_skills": total,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "exact_matched_skills": exact_matched_skills,

        "semantic_only_skills": semantic_only_skills,

        "match_percentage": round(
            match_percentage,
            2
        ),

        "results": results,

        "threshold": threshold

    }
