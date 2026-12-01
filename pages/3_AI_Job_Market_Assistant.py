
import sys
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATH CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import ollama

from src.rag_engine import generate_rag_answer


# --------------------------------------------------
# 2. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareerIQ AI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.sidebar.title("🎯 CareerIQ")
st.sidebar.caption("AI-Powered Job Market Intelligence")
st.sidebar.divider()

navigation_options = [
    "Dashboard",
    "Explore Job Postings",
    "Skill Demand Analysis",
    "Country Comparison",
    "Role Comparison",
    "Job Market Clustering",
    "Job Seniority Analysis",
    "Resume Analyzer",
    "AI Job Market Assistant"
]

selected_page = st.sidebar.radio(
    "CareerIQ Navigation",
    navigation_options,
    index=8,
    key="assistant_navigation"
)

if selected_page != "Resume Analyzer":
    if selected_page == "AI Job Market Assistant":
        st.switch_page("pages/3_AI_Job_Market_Assistant.py")
    else:
        st.switch_page("app.py")


# --------------------------------------------------
# 3. HEADER
# --------------------------------------------------

st.title("🤖 CareerIQ - AI Job Market Assistant")

st.markdown(
    """
    Explore global job-market information using Artificial
    Intelligence, Natural Language Processing and
    Retrieval-Augmented Generation (RAG).

    Ask questions about job roles, technical skills,
    technologies and industry requirements.
    """
)

st.divider()


# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🔍 Search Filters")

selected_role = st.sidebar.selectbox(
    "Select Job Role",
    [
        "All Roles",
        "Data Scientist",
        "Data Analyst",
        "Data Engineer",
        "ML Engineer"
    ]
)

selected_country = st.sidebar.selectbox(
    "Select Country",
    [
        "All Countries",
        "India",
        "United States",
        "United Kingdom",
        "Canada",
        "Australia"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("About CareerIQ")

st.sidebar.markdown(
    """
    **Technologies Used**

    - Python
    - Streamlit
    - NLP
    - Sentence Transformers
    - ChromaDB
    - Ollama
    - Qwen 2.5 Local AI
    - Retrieval-Augmented Generation
    """
)


# --------------------------------------------------
# 5. DATASET INFORMATION
# --------------------------------------------------

if selected_country == "India":

    st.warning(
        """
        Historical Data Notice:

        The Indian job postings used in this project are
        approximately from 2015–2017. They are included
        for academic analysis and should not be treated
        as current job-market trends.
        """
    )

elif selected_country == "All Countries":

    st.info(
        """
        CareerIQ combines job postings from India,
        United States, United Kingdom, Canada and Australia.
        The Indian dataset contains historical postings
        from approximately 2015–2017.
        """
    )


# --------------------------------------------------
# 6. QUESTION INPUT
# --------------------------------------------------

st.subheader("💬 Ask CareerIQ")

question = st.text_area(
    "Enter your question",
    placeholder=(
        "Example: What skills are commonly required "
        "for Data Scientist jobs?"
    ),
    height=110
)

analyze_button = st.button(
    "🚀 Generate AI Answer",
    type="primary",
    width="stretch"
)


# --------------------------------------------------
# 7. ANSWER GENERATION
# --------------------------------------------------

if analyze_button:

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        st.divider()

        st.subheader("🤖 CareerIQ AI Answer")

        try:

            with st.spinner(
                "Searching job descriptions and generating answer..."
            ):

                result = generate_rag_answer(
                    question=question.strip(),
                    top_k=20,
                    selected_role=selected_role,
                    selected_country=selected_country
                )

            # --------------------------------------
            # EXTRACT ANSWER AND SOURCES
            # --------------------------------------

            if isinstance(result, dict):

                answer = result.get(
                    "answer",
                    "No answer generated."
                )

                sources = result.get(
                    "sources",
                    []
                )

            else:

                answer = str(result)
                sources = []

            # --------------------------------------
            # DISPLAY ANSWER
            # --------------------------------------

            st.markdown(answer)

            st.caption(
                f"Selected Role: {selected_role} | "
                f"Selected Country: {selected_country}"
            )

            # --------------------------------------
            # DISPLAY SOURCES
            # --------------------------------------

            st.divider()

            st.subheader("📚 Retrieved Job Sources")

            if sources:

                st.write(
                    f"Retrieved {len(sources)} job postings."
                )

                for index, source in enumerate(
                    sources,
                    start=1
                ):

                    job_title = source.get(
                        "job_title",
                        "Unknown Job Title"
                    )

                    company = source.get(
                        "company",
                        "Unknown Company"
                    )

                    country = source.get(
                        "country",
                        "Unknown Country"
                    )

                    distance = source.get(
                        "distance"
                    )

                    with st.expander(
                        f"{index}. {job_title} - {company}"
                    ):

                        st.write(
                            "**Job Title:**",
                            job_title
                        )

                        st.write(
                            "**Company:**",
                            company
                        )

                        st.write(
                            "**Country:**",
                            country
                        )

                        if distance is not None:

                            st.write(
                                "**Similarity Distance:**",
                                round(float(distance), 4)
                            )

            else:

                st.info(
                    "No relevant job sources were retrieved."
                )

        except Exception as error:

            st.error(
                f"Unable to generate answer: {error}"
            )

            st.info(
                """
                Check whether:

                1. Ollama is running.
                2. Qwen 2.5 1.5B is installed.
                3. The global ChromaDB has been created.
                4. The RAG engine is configured correctly.
                """
            )


# --------------------------------------------------
# 8. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CareerIQ | AI-Powered Job Market Intelligence "
    "& Skill Gap Analyzer"
)
