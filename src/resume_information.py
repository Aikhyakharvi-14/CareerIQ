
import re


# ---------------------------------------------
# SOFT SKILLS
# ---------------------------------------------

SOFT_SKILLS = {
    "communication",
    "teamwork",
    "adaptability",
    "time management",
    "problem solving",
    "leadership",
    "collaboration",
    "critical thinking",
    "creativity",
    "teamwork and collaboration"
}


# ---------------------------------------------
# ITEMS THAT ARE NOT TECHNICAL SKILLS
# ---------------------------------------------

NON_SKILLS = {
    "commerce"
}


# ---------------------------------------------
# RESUME SECTION HEADINGS
# ---------------------------------------------

SECTION_HEADINGS = {
    "education": [
        "education",
        "academic background",
        "educational qualification",
        "educational qualifications",
        "academic qualifications"
    ],

    "certifications": [
        "certifications",
        "certificates",
        "certification",
        "professional certifications",
        "courses and certifications"
    ],

    "projects": [
        "academic project",
        "academic projects",
        "projects",
        "project experience",
        "academic projects and research",
        "personal projects"
    ],

    "internship": [
        "internship experience",
        "internships",
        "internship",
        "work experience",
        "professional experience",
        "employment history",
        "work history"
    ],

    "activities": [
        "extra curricular activities achievements",
        "extracurricular activities achievements",
        "extra curricular activities",
        "extracurricular activities",
        "extra curricular achievements",
        "extracurricular achievements",
        "achievements",
        "activities",
        "positions of responsibility",
        "co curricular activities"
    ],

    "skills": [
        "skills",
        "technical skills",
        "key skills",
        "professional skills",
        "technical and soft skills"
    ]
}


# ---------------------------------------------
# NORMALIZE RESUME HEADINGS
# ---------------------------------------------

def normalize_heading(line):
    """
    Convert headings into a standard format.

    Example:
    EXTRA – CURRICULAR ACTIVITIES & ACHIEVEMENTS
    becomes:
    extra curricular activities achievements
    """

    line = line.lower()

    # Replace punctuation and special characters with spaces
    line = re.sub(r"[^a-z0-9]+", " ", line)

    # Remove extra spaces
    line = re.sub(r"\s+", " ", line)

    return line.strip()


# ---------------------------------------------
# BUILD HEADING LOOKUP
# ---------------------------------------------

HEADING_LOOKUP = {}

for section, headings in SECTION_HEADINGS.items():

    for heading in headings:

        normalized = normalize_heading(heading)

        HEADING_LOOKUP[normalized] = section


# ---------------------------------------------
# DETECT RESUME SECTION HEADINGS
# ---------------------------------------------

def detect_section_heading(line):
    """
    Identify whether a line is a recognized section heading.
    """

    normalized = normalize_heading(line)

    return HEADING_LOOKUP.get(normalized)


# ---------------------------------------------
# EXTRACT RESUME SECTIONS
# ---------------------------------------------

def extract_resume_sections(text):
    """
    Extract content under common resume section headings.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    heading_positions = []

    for index, line in enumerate(lines):

        section = detect_section_heading(line)

        if section:

            heading_positions.append(
                (index, section)
            )

    sections = {
        section: "Not clearly provided"
        for section in SECTION_HEADINGS
    }

    for position, (start, section) in enumerate(
        heading_positions
    ):

        end = (
            heading_positions[position + 1][0]
            if position + 1 < len(heading_positions)
            else len(lines)
        )

        content = "\n".join(
            lines[start + 1:end]
        ).strip()

        if content:

            if sections[section] == "Not clearly provided":
                sections[section] = content

            else:
                sections[section] += "\n" + content

    return sections


# ---------------------------------------------
# CLASSIFY TECHNICAL AND SOFT SKILLS
# ---------------------------------------------

def classify_skills(skills):
    """
    Separate technical skills from soft skills.
    """

    technical_skills = []
    soft_skills = []

    for skill in skills:

        normalized = skill.strip().lower()

        if normalized in NON_SKILLS:
            continue

        if normalized in SOFT_SKILLS:

            soft_skills.append(skill)

        else:

            technical_skills.append(skill)

    return {
        "technical_skills": technical_skills,
        "soft_skills": soft_skills
    }


# ---------------------------------------------
# EXTRACT COMPLETE RESUME INFORMATION
# ---------------------------------------------

def extract_resume_information(text, skills):
    """
    Extract structured information from a resume.
    """

    sections = extract_resume_sections(text)

    skill_categories = classify_skills(skills)

    return {

        "education": sections["education"],

        "certifications": sections["certifications"],

        "projects": sections["projects"],

        "internship": sections["internship"],

        "activities": sections["activities"],

        "technical_skills": skill_categories[
            "technical_skills"
        ],

        "soft_skills": skill_categories[
            "soft_skills"
        ]

    }
