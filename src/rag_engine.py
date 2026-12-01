
import pandas as pd
import chromadb
import ollama

from sentence_transformers import SentenceTransformer
from pathlib import Path


# ==================================================
# 1. CONFIGURATION
# ==================================================

DATA_FILE = Path("data/processed/careeriq_global_master.csv")

DB_PATH = Path("database/chroma_db_global")

COLLECTION_NAME = "careeriq_global_jobs"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

OLLAMA_MODEL = "qwen2.5:1.5b"

BATCH_SIZE = 100


# ==================================================
# 2. ROLE CLASSIFICATION
# ==================================================

def classify_job_role(title):

    title = str(title).lower()

    if "data scientist" in title:
        return "Data Scientist"

    elif "data analyst" in title or "business analyst" in title:
        return "Data Analyst"

    elif "data engineer" in title:
        return "Data Engineer"

    elif (
        "machine learning" in title
        or "ml engineer" in title
    ):
        return "ML Engineer"

    return "Other"


# ==================================================
# 3. LOAD EMBEDDING MODEL
# ==================================================

print("\nLoading CareerIQ embedding model...")

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL
)

print("Embedding model loaded successfully!")


# ==================================================
# 4. CONNECT TO CHROMADB
# ==================================================

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)


# ==================================================
# 5. LOAD GLOBAL DATASET
# ==================================================

def build_vector_database():

    print("\nCareerIQ Global Vector Database")
    print("=" * 50)

    if not DATA_FILE.exists():

        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    print("Dataset loaded:", len(df), "postings")

    required_columns = [
        "job_summary",
        "job_title",
        "company",
        "search_country"
    ]

    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"Required column missing: {column}"
            )

    # Clean data

    for column in required_columns:

        df[column] = (
            df[column]
            .fillna("Unknown")
            .astype(str)
        )

    df = df[
        df["job_summary"].str.strip().ne("")
        & df["job_summary"].str.lower().ne("unknown")
    ].copy()

    df = df.reset_index(drop=True)

    print("Usable job descriptions:", len(df))

    # Recreate only the global collection

    try:

        client.delete_collection(
            COLLECTION_NAME
        )

    except Exception:

        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": "CareerIQ Global Job Postings"
        }
    )

    # Process dataset in batches

    print("\nCreating embeddings...")

    for start in range(0, len(df), BATCH_SIZE):

        batch = df.iloc[
            start:start + BATCH_SIZE
        ]

        documents = batch[
            "job_summary"
        ].tolist()

        ids = [
            f"global_job_{start + i}"
            for i in range(len(batch))
        ]

        metadatas = []

        for _, row in batch.iterrows():

            title = row["job_title"]

            metadatas.append({

                "job_title": title[:500],

                "company": row["company"][:500],

                "country": row["search_country"][:100],

                "role_category": classify_job_role(title),

                "job_location": str(
                    row.get("job_location", "Unknown")
                )[:500],

                "job_link": str(
                    row.get("job_link", "")
                )[:500]

            })

        embeddings = embedding_model.encode(
            documents,
            show_progress_bar=False
        ).tolist()

        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Processed {min(start + BATCH_SIZE, len(df))}"
            f" / {len(df)}"
        )

    print("\nGLOBAL VECTOR DATABASE CREATED!")
    print("Total documents:", collection.count())
    print("Database location:", DB_PATH)

    return collection


# ==================================================
# 6. CONNECT TO EXISTING GLOBAL COLLECTION
# ==================================================

def get_collection():

    try:

        collection = client.get_collection(
            COLLECTION_NAME
        )

        if collection.count() == 0:

            raise ValueError(
                "Global vector database is empty."
            )

        return collection

    except Exception as error:

        raise RuntimeError(
            "Global vector database not found or empty. "
            "Run: python src/rag_engine.py"
        ) from error


# ==================================================
# 7. RETRIEVE RELEVANT JOBS
# ==================================================

def retrieve_relevant_jobs(
    question,
    top_k=5,
    selected_role=None,
    selected_country=None
):

    collection = get_collection()

    query_embedding = embedding_model.encode(
        [question]
    ).tolist()

    conditions = []

    # Role filter

    if selected_role and selected_role != "All Roles":

        conditions.append({
            "role_category": selected_role
        })

    # Country filter

    if (
        selected_country
        and selected_country != "All Countries"
    ):

        conditions.append({
            "country": selected_country
        })

    # Combine filters

    where = None

    if len(conditions) == 1:

        where = conditions[0]

    elif len(conditions) > 1:

        where = {
            "$and": conditions
        }

    # Vector search

    results = collection.query(

        query_embeddings=query_embedding,

        n_results=min(
            top_k,
            collection.count()
        ),

        where=where,

        include=[
            "documents",
            "metadatas",
            "distances"
        ]

    )

    jobs = []

    if not results["documents"]:

        return jobs

    documents = results["documents"][0]

    metadatas = results["metadatas"][0]

    distances = results["distances"][0]

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        jobs.append({

            "description": document,

            "metadata": metadata,

            "distance": distance

        })

    return jobs


# ==================================================
# 8. GENERATE RAG ANSWER
# ==================================================

def generate_rag_answer(
    question,
    top_k=5,
    selected_role=None,
    selected_country=None
):

    jobs = retrieve_relevant_jobs(

        question=question,

        top_k=top_k,

        selected_role=selected_role,

        selected_country=selected_country

    )

    if not jobs:

        return {

            "answer": (
                "No relevant job postings were found "
                "for the selected role and country. "
                "Try changing your filters."
            ),

            "sources": []

        }

    # Build context

    context = ""

    for index, job in enumerate(
        jobs,
        start=1
    ):

        metadata = job["metadata"]

        context += f"""
SOURCE {index}

Job Title: {metadata.get("job_title", "Unknown")}

Company: {metadata.get("company", "Unknown")}

Country: {metadata.get("country", "Unknown")}

Job Description:
{job["description"][:2500]}

-----------------------------
"""

    # Prompt

    prompt = f"""
You are CareerIQ, an AI-powered job market intelligence assistant.

Answer the user's question using ONLY the job descriptions
provided in the context.

IMPORTANT RULES:

1. Do not invent statistics or facts.
2. Do not claim a skill is common based on one posting.
3. Mention technologies only when supported by the context.
4. Separate programming languages, tools and frameworks.
5. Explain findings in simple and clear language.
6. Mention when the available evidence is limited.
7. Do not present historical postings as current trends.
8. Do not make unsupported salary or demand claims.
9. Keep your answer concise and organised.

JOB POSTING CONTEXT:

{context}

USER QUESTION:

{question}

Provide a useful answer using short headings and bullet points.
"""

    # Call local Ollama model

    try:

        response = ollama.chat(

            model=OLLAMA_MODEL,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            options={
                "temperature": 0.2
            }

        )

        answer = response["message"]["content"]

    except Exception as error:

        raise RuntimeError(
            f"Ollama answer generation failed: {error}"
        ) from error

    # Prepare source information

    sources = []

    for job in jobs:

        metadata = job["metadata"]

        sources.append({

            "job_title": metadata.get(
                "job_title",
                "Unknown"
            ),

            "company": metadata.get(
                "company",
                "Unknown"
            ),

            "country": metadata.get(
                "country",
                "Unknown"
            ),

            "distance": job["distance"]

        })

    return {

        "answer": answer,

        "sources": sources

    }


# ==================================================
# 9. BUILD DATABASE WHEN RUN DIRECTLY
# ==================================================

if __name__ == "__main__":

    build_vector_database()
