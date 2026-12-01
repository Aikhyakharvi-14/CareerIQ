
import re
import fitz
import docx
import spacy

from io import BytesIO
from pathlib import Path
from spacy.matcher import PhraseMatcher


# ---------------------------------------------
# NLP SETUP
# ---------------------------------------------

nlp = spacy.blank("en")

matcher = PhraseMatcher(
    nlp.vocab,
    attr="LOWER"
)


# ---------------------------------------------
# TECHNICAL SKILL DICTIONARY
# ---------------------------------------------

skill_aliases = {
    "Python": ["python"],
    "SQL": ["sql", "structured query language"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "R": ["r programming", "r language"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "Natural Language Processing": [
        "natural language processing", "nlp"
    ],
    "Computer Vision": ["computer vision"],
    "Generative AI": ["generative ai", "genai"],
    "Large Language Models": [
        "large language models", "llm", "llms"
    ],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Tableau": ["tableau"],
    "Power BI": ["power bi"],
    "Excel": ["excel", "microsoft excel"],
    "Apache Spark": ["apache spark", "spark"],
    "Hadoop": ["hadoop"],
    "Kafka": ["kafka", "apache kafka"],
    "AWS": ["aws", "amazon web services"],
    "Microsoft Azure": ["microsoft azure", "azure"],
    "Google Cloud": ["google cloud", "gcp"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "Git": ["git"],
    "GitHub": ["github"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb"],
    "Snowflake": ["snowflake"],
    "Databricks": ["databricks"],
    "ETL": ["etl"],
    "Data Warehousing": ["data warehousing"],
    "Data Visualization": ["data visualization"],
    "Data Analysis": ["data analysis"],
    "Statistics": ["statistics", "statistical analysis"],
    "JavaScript": ["javascript"],
    "Scala": ["scala"],
    "Go": ["golang"],
    "PHP": ["php"],
    "Ruby": ["ruby"],
    "HTML": ["html"],
    "CSS": ["css"],
    "Flask": ["flask"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "Tally Prime": ["tally prime", "tally"],
    "Microsoft Word": ["ms word", "microsoft word"],
    "Microsoft PowerPoint": ["powerpoint", "ms powerpoint"],
    "Microsoft Access": ["ms access", "microsoft access"],
    "Communication": ["communication"],
    "Teamwork": ["teamwork", "teamwork and collaboration"],
    "Adaptability": ["adaptability"],
    "Time Management": ["time management"],
    "Accounting": ["accounting"],
    "Commerce": ["commerce"]
}


# Build PhraseMatcher patterns
for canonical_skill, aliases in skill_aliases.items():

    patterns = [
        nlp.make_doc(alias)
        for alias in aliases
    ]

    matcher.add(canonical_skill, patterns)


# ---------------------------------------------
# EXTRACT PDF TEXT
# ---------------------------------------------

def extract_pdf_text(file_data):

    document = fitz.open(
        stream=file_data,
        filetype="pdf"
    )

    text = ""

    for page in document:
        text += page.get_text() + "\n"

    document.close()

    return text


# ---------------------------------------------
# EXTRACT DOCX TEXT
# ---------------------------------------------

def extract_docx_text(file_data):

    document = docx.Document(
        BytesIO(file_data)
    )

    return "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
    )


# ---------------------------------------------
# NLP SKILL EXTRACTION
# ---------------------------------------------

def extract_skills(text):

    doc = nlp(text)

    matches = matcher(doc)

    found_skills = set()

    for match_id, start, end in matches:

        skill = nlp.vocab.strings[match_id]

        found_skills.add(skill)

    return sorted(found_skills)


# ---------------------------------------------
# EMAIL EXTRACTION
# ---------------------------------------------

def extract_email(text):

    emails = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    return emails[0] if emails else "Not found"


# ---------------------------------------------
# PHONE EXTRACTION
# ---------------------------------------------

def extract_phone(text):

    phones = re.findall(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )

    return phones[0].strip() if phones else "Not found"


# ---------------------------------------------
# MAIN RESUME PARSER
# ---------------------------------------------

def parse_resume(file_data, filename):

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":

        text = extract_pdf_text(file_data)

    elif extension == ".docx":

        text = extract_docx_text(file_data)

    else:

        raise ValueError(
            "Only PDF and DOCX files are supported."
        )

    skills = extract_skills(text)

    return {
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": skills,
        "skill_count": len(skills),
        "full_text": text
    }
