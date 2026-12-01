
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

COMPARISON_FILE = (
    BASE_DIR / "data" / "processed" / "role_skill_comparison.csv"
)


def normalize_skill(skill):
    aliases = {
        "spark": "apache spark",
        "azure": "microsoft azure",
        "google cloud": "google cloud",
        "scikit-learn": "scikit-learn",
        "nlp": "natural language processing"
    }

    value = str(skill).strip().lower()
    return aliases.get(value, value)


def compare_resume_to_role(resume_skills, selected_role, top_n=15):

    if not COMPARISON_FILE.exists():
        raise FileNotFoundError(
            "Role comparison dataset was not found. "
            "Run src/role_comparison.py first."
        )

    df = pd.read_csv(COMPARISON_FILE)

    required_columns = {
    "job_role", "skill", "demand_percentage"
    }

    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"Unexpected CSV columns: {list(df.columns)}"
        )

    role_data = df[
    df["job_role"].astype(str).str.lower()
    == selected_role.lower()
    ].copy()

    if role_data.empty:
        raise ValueError(
            f"No skill data found for {selected_role}."
        )

    role_data = role_data.sort_values(
        "demand_percentage",
        ascending=False
    ).head(top_n)

    resume_skill_set = {
        normalize_skill(skill) for skill in resume_skills
    }

    role_data["normalized_skill"] = (
        role_data["skill"].apply(normalize_skill)
    )

    role_data["matched"] = role_data[
        "normalized_skill"
    ].isin(resume_skill_set)

    matched_skills = role_data.loc[
        role_data["matched"], "skill"
    ].tolist()

    missing_skills = role_data.loc[
        ~role_data["matched"], "skill"
    ].tolist()

    total_weight = role_data["demand_percentage"].sum()

    matched_weight = role_data.loc[
        role_data["matched"], "demand_percentage"
    ].sum()

    match_percentage = (
        matched_weight / total_weight * 100
        if total_weight > 0 else 0
    )

    return {
        "role": selected_role,
        "match_percentage": round(match_percentage, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "required_skills": role_data["skill"].tolist()
    }
