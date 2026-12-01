
import streamlit as st

from src.resume_parser import parse_resume
from src.resume_information import extract_resume_information
from src.semantic_matcher import semantic_match_resume
from src.roadmap import generate_learning_roadmap


# ==================================================
# HELPER FUNCTION
# ==================================================

def display_section_items(items):

    if isinstance(items, str):
        items = [items]

    if items:
        for item in items:
            if str(item).strip():
                st.write(f"• {item}")
    else:
        st.write("Not clearly provided")


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CareerIQ - Resume Analyzer",
    page_icon="🎯",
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
    index=7,
    key="resume_navigation"
)

if selected_page != "Resume Analyzer":
    if selected_page == "AI Job Market Assistant":
        st.switch_page("pages/3_AI_Job_Market_Assistant.py")
    else:
        st.switch_page("app.py")



# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "resume_result" not in st.session_state:
    st.session_state.resume_result = None

if "resume_information" not in st.session_state:
    st.session_state.resume_information = None

if "semantic_result" not in st.session_state:
    st.session_state.semantic_result = None

if "analyzed_filename" not in st.session_state:
    st.session_state.analyzed_filename = None

if "previous_role" not in st.session_state:
    st.session_state.previous_role = None


# ==================================================
# CAREER ROLE SELECTION
# ==================================================

st.header("Choose Your Career Goal")

selected_role = st.selectbox(
    "Select the job role you want to pursue:",
    [
        "Data Analyst",
        "Data Scientist",
        "Data Engineer",
        "ML Engineer"
    ]
)

# Reset matching results if role changes
if st.session_state.previous_role != selected_role:

    st.session_state.semantic_result = None
    st.session_state.previous_role = selected_role


# ==================================================
# RESUME UPLOAD
# ==================================================

st.header("Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume in PDF or DOCX format",
    type=["pdf", "docx"]
)


if uploaded_file is not None:

    # Reset old results when a different file is uploaded
    if st.session_state.analyzed_filename != uploaded_file.name:

        st.session_state.resume_result = None
        st.session_state.resume_information = None
        st.session_state.semantic_result = None

    if st.button("Analyze Resume", type="primary"):

        try:

            with st.spinner("Analysing your resume..."):

                file_data = uploaded_file.getvalue()

                # Parse resume
                result = parse_resume(
                    file_data,
                    uploaded_file.name
                )

                # Extract structured information
                information = extract_resume_information(
                    result["full_text"],
                    result["skills"]
                )

                st.session_state.resume_result = result
                st.session_state.resume_information = information
                st.session_state.semantic_result = None
                st.session_state.analyzed_filename = uploaded_file.name

            st.success("Resume analysed successfully!")

        except Exception as e:

            st.error(f"Resume analysis failed: {e}")


# ==================================================
# DISPLAY RESUME ANALYSIS
# ==================================================

if st.session_state.resume_result is not None:

    result = st.session_state.resume_result
    information = st.session_state.resume_information

    st.divider()

    st.header("Resume Analysis Results")


    # --------------------------------------------------
    # CONTACT INFORMATION
    # --------------------------------------------------

    st.subheader("Contact Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Email:**")
        st.write(result.get("email") or "Not found")

    with col2:

        st.write("**Phone:**")
        st.write(result.get("phone") or "Not found")


    # --------------------------------------------------
    # TECHNICAL SKILLS
    # --------------------------------------------------

    st.subheader("Technical Skills")

    technical_skills = information.get(
        "technical_skills", []
    )

    display_section_items(technical_skills)


    # --------------------------------------------------
    # SOFT SKILLS
    # --------------------------------------------------

    st.subheader("Soft Skills")

    soft_skills = information.get(
        "soft_skills", []
    )

    display_section_items(soft_skills)


    # --------------------------------------------------
    # EDUCATION
    # --------------------------------------------------

    st.subheader("Education")

    display_section_items(
        information.get("education", [])
    )


    # --------------------------------------------------
    # CERTIFICATIONS
    # --------------------------------------------------

    st.subheader("Certifications")

    display_section_items(
        information.get("certifications", [])
    )


    # --------------------------------------------------
    # PROJECTS
    # --------------------------------------------------

    st.subheader("Projects")

    display_section_items(
        information.get("projects", [])
    )


    # --------------------------------------------------
    # INTERNSHIP / WORK EXPERIENCE
    # --------------------------------------------------

    st.subheader("Internship / Work Experience")

    display_section_items(
        information.get("internship", [])
    )


    # --------------------------------------------------
    # ACTIVITIES AND ACHIEVEMENTS
    # --------------------------------------------------

    st.subheader("Activities and Achievements")

    display_section_items(
        information.get("activities", [])
    )


    # --------------------------------------------------
    # EXTRACTED RESUME TEXT
    # --------------------------------------------------

    with st.expander("View Extracted Resume Text"):

        st.text(result.get("full_text", ""))


    # ==================================================
    # AI-POWERED CAREER MATCHING
    # ==================================================

    st.divider()

    st.header("AI-Powered Career Matching")

    st.write(
        f"Compare your resume with the requirements "
        f"for the **{selected_role}** role."
    )


    if st.button("Run Semantic Matching", type="primary"):

        try:

            with st.spinner(
                "Comparing your skills with job requirements..."
            ):

                semantic_result = semantic_match_resume(
                    full_text=result["full_text"],
                    selected_role=selected_role,
                    extracted_skills=result["skills"]
                )

                st.session_state.semantic_result = semantic_result

            st.success("Career matching completed!")

        except Exception as e:

            st.session_state.semantic_result = None

            st.error(
                f"Could not complete job role matching: {e}"
            )


    # ==================================================
    # DISPLAY MATCHING RESULTS
    # ==================================================

    semantic_result = st.session_state.semantic_result

    if semantic_result is not None:

        st.subheader("Career Match Results")

        match_percentage = semantic_result.get(
            "match_percentage", 0
        )

        matched_skills = semantic_result.get(
            "matched_skills", []
        )

        missing_skills = semantic_result.get(
            "missing_skills", []
        )


        # --------------------------------------------------
        # MATCHING METRICS
        # --------------------------------------------------

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Semantic Match Score",
                f"{match_percentage:.2f}%"
            )

        with col2:

            st.metric(
                "Matched Skills",
                len(matched_skills)
            )

        with col3:

            st.metric(
                "Missing Skills",
                len(missing_skills)
            )


        st.progress(
            max(
                0.0,
                min(float(match_percentage) / 100, 1.0)
            )
        )


        # --------------------------------------------------
        # EXACT SKILL MATCHES
        # --------------------------------------------------

        st.subheader("Exact Skill Matches")

        exact_matches = semantic_result.get(
            "exact_matched_skills", []
        )

        display_section_items(exact_matches)


        # --------------------------------------------------
        # ADDITIONAL SEMANTIC MATCHES
        # --------------------------------------------------

        st.subheader("Additional Semantic Matches")

        semantic_only = semantic_result.get(
            "semantic_only_skills", []
        )

        if semantic_only:
            for skill in semantic_only:
                st.write(f"• {skill}")
        else:
            st.info("No additional semantic matches identified.")


        # --------------------------------------------------
        # MISSING SKILLS
        # --------------------------------------------------

        st.subheader("Skills to Improve")

        display_section_items(missing_skills)


        # --------------------------------------------------
        # MATCHING EVIDENCE
        # --------------------------------------------------

        with st.expander("View Skill Matching Evidence"):

            for item in semantic_result.get("results", []):

                st.write(f"**{item['skill']}**")

                st.write(
                    f"Similarity Score: "
                    f"{item['similarity_score']:.2f}"
                )

                st.write(
                    f"Match Type: {item['match_type']}"
                )

                if item.get("evidence"):

                    st.write(
                        f"Resume Evidence: {item['evidence']}"
                    )

                st.divider()


        # ==================================================
        # PERSONALIZED LEARNING ROADMAP
        # ==================================================

        st.divider()

        st.header("Personalized Learning Roadmap")

        if missing_skills:

            roadmap = generate_learning_roadmap(
                missing_skills
            )

            st.write(
                f"Follow this learning plan to improve "
                f"your readiness for the **{selected_role}** role."
            )

            for item in roadmap:

                with st.expander(
                    f"Week {item['week']} — {item['skill']}"
                ):

                    st.write("**Learning Objective:**")

                    st.write(item["objective"])

                    st.write("**Estimated Duration:**")

                    st.write(item["duration"])

                    st.write("**Practical Task:**")

                    st.write(item["task"])

                    st.write("**Learning Resource:**")

                    st.markdown(
                        f"[{item['resource']}]({item['url']})"
                    )

        else:

            st.success(
                "Excellent! No missing skills were identified "
                "for this career role."
            )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "CareerIQ | AI-Powered Job Market Intelligence "
    "& Skill Gap Analyzer"
)
