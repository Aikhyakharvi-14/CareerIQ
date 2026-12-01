
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import re
from src.excel_export import create_excel_file
from src.pdf_report import generate_pdf_report

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareerIQ | Job Market Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "processed" / "careeriq_global_master.csv"

SKILL_PATH = BASE_DIR / "data" / "processed" / "global_skill_demand.csv"

COUNTRY_SKILL_PATH = BASE_DIR / "data" / "processed" / "country_skill_demand.csv"

ROLE_PATH = BASE_DIR / "data" / "processed" / "global_role_skill_comparison.csv"

COUNTRY_ROLE_PATH = BASE_DIR / "data" / "processed" / "country_role_skill_comparison.csv"

CLUSTER_PATH = BASE_DIR / "data" / "processed" / "job_clustering_results.csv"

EXPERIENCE_PATH = BASE_DIR / "data" / "processed" / "experience_analysis.csv"

CLUSTER_IMAGE_PATH = BASE_DIR / "reports" / "job_clustering.png"

EXPERIENCE_IMAGE_PATH = BASE_DIR / "reports" / "experience_distribution.png"

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_csv(path):
    if Path(path).exists():
        return pd.read_csv(path)
    return pd.DataFrame()


jobs_df = load_csv(DATA_PATH)
skill_df = load_csv(SKILL_PATH)
country_skill_df = load_csv(COUNTRY_SKILL_PATH)
role_df = load_csv(ROLE_PATH)
country_role_df = load_csv(COUNTRY_ROLE_PATH)
cluster_df = load_csv(CLUSTER_PATH)
experience_df = load_csv(EXPERIENCE_PATH)

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_column(df, possible_names):
    """Find a column using possible alternative names."""
    if df.empty:
        return None

    lookup = {str(col).lower().strip(): col for col in df.columns}

    for name in possible_names:
        if name.lower() in lookup:
            return lookup[name.lower()]

    return None


def clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def classify_role(title):
    title = str(title).lower()

    if "data scientist" in title:
        return "Data Scientist"

    if "data analyst" in title or "business analyst" in title:
        return "Data Analyst"

    if "data engineer" in title:
        return "Data Engineer"

    if "machine learning" in title or "ml engineer" in title:
        return "ML Engineer"

    if "ai engineer" in title or "artificial intelligence" in title:
        return "AI Engineer"

    return "Other"


def add_excel_download(df, filename, button_label="Download Excel"):
    if df is not None and not df.empty:
        excel_data = create_excel_file({
            "CareerIQ Data": df
        })

        st.download_button(
            label=f"📥 {button_label}",
            data=excel_data,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

def add_pdf_download(df, title, summary, filename):
    if df is not None and not df.empty:

        pdf_data = generate_pdf_report(
            title=title,
            summary=summary,
            dataframe=df
        )

        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_data,
            file_name=filename,
            mime="application/pdf"
        )


# --------------------------------------------------
# PREPARE JOB DATA
# --------------------------------------------------

if not jobs_df.empty:

    title_col = find_column(
        jobs_df,
        ["job_title", "title", "job"]
    )

    company_col = find_column(
        jobs_df,
        ["company", "company_name"]
    )

    country_col = find_column(
        jobs_df,
        ["search_country", "country"]
    )

    location_col = find_column(
        jobs_df,
        ["job_location", "location"]
    )

    skills_col = find_column(
        jobs_df,
        ["job_skills", "skills", "extracted_skills"]
    )

    description_col = find_column(
        jobs_df,
        ["job_summary", "description", "job_description"]
    )

    level_col = find_column(
        jobs_df,
        ["job_level", "experience_level", "level"]
    )

    type_col = find_column(
        jobs_df,
        ["job_type", "employment_type"]
    )

    link_col = find_column(
        jobs_df,
        ["job_link", "url", "link"]
    )

    jobs_df["dashboard_role"] = (
        jobs_df[title_col].apply(classify_role)
        if title_col else "Other"
    )


# --------------------------------------------------
# CAREERIQ UNIFIED SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🎯 CareerIQ")

st.sidebar.caption(
    "AI-Powered Job Market Intelligence & Skill Gap Analyzer"
)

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

page = st.sidebar.radio(
    "CareerIQ Navigation",
    navigation_options,
    key="careeriq_navigation"
)

if page == "Resume Analyzer":
    st.switch_page("pages/8_Resume_Analyzer.py")

elif page == "AI Job Market Assistant":
    st.switch_page("pages/3_AI_Job_Market_Assistant.py")

st.sidebar.divider()
st.sidebar.caption("Global Job Market Dataset")

if not jobs_df.empty:
    st.sidebar.metric(
        "Total Job Postings",
        f"{len(jobs_df):,}"
    )

    if country_col:
        st.sidebar.metric(
            "Countries",
            jobs_df[country_col].nunique()
        )

st.sidebar.caption("CareerIQ | MSc Data Science Project")


# --------------------------------------------------
# PAGE 1: DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("🎯 CareerIQ Dashboard")

    st.write(
        "Explore global job market trends, in-demand skills, "
        "job roles, and seniority patterns."
    )

    if jobs_df.empty:
        st.error(
            "Global job dataset not found. "
            "Check data/processed/careeriq_global_master.csv."
        )

    else:

        total_jobs = len(jobs_df)

        total_countries = (
            jobs_df[country_col].nunique()
            if country_col else 0
        )

        total_companies = (
            jobs_df[company_col].nunique()
            if company_col else 0
        )

        target_roles = (
            jobs_df["dashboard_role"].isin(
                [
                    "Data Scientist",
                    "Data Analyst",
                    "Data Engineer",
                    "ML Engineer",
                    "AI Engineer"
                ]
            ).sum()
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Job Postings", f"{total_jobs:,}")
        c2.metric("Countries", total_countries)
        c3.metric("Companies", total_companies)
        c4.metric("Target Role Postings", f"{target_roles:,}")

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("Job Postings by Country")

            if country_col:
                country_counts = (
                    jobs_df[country_col]
                    .value_counts()
                    .reset_index()
                )

                country_counts.columns = ["Country", "Job Count"]

                fig = px.bar(
                    country_counts,
                    x="Country",
                    y="Job Count",
                    color="Country",
                    title="Global Job Distribution"
                )

                st.plotly_chart(fig, width="stretch")

        with right:

            st.subheader("Job Roles Distribution")

            role_counts = (
                jobs_df["dashboard_role"]
                .value_counts()
                .reset_index()
            )

            role_counts.columns = ["Role", "Job Count"]

            fig = px.pie(
                role_counts,
                names="Role",
                values="Job Count",
                hole=0.4,
                title="Distribution of Job Roles"
            )

            st.plotly_chart(fig, width="stretch")

        if title_col:

            st.subheader("Most Common Job Titles")

            top_titles = (
                jobs_df[title_col]
                .value_counts()
                .head(10)
                .reset_index()
            )

            top_titles.columns = ["Job Title", "Count"]

            fig = px.bar(
                top_titles,
                x="Count",
                y="Job Title",
                orientation="h",
                title="Top 10 Job Titles"
            )

            st.plotly_chart(fig, width="stretch")

# --------------------------------------------------
# PAGE 2: EXPLORE JOB POSTINGS
# --------------------------------------------------

elif page == "Explore Job Postings":

    st.title("🔎 Explore Job Postings")

    if jobs_df.empty:
        st.warning("Job dataset is unavailable.")

    else:

        filtered = jobs_df.copy()

        search = st.text_input(
            "Search by job title or company"
        )

        if search:
            search_mask = pd.Series(False, index=filtered.index)

            if title_col:
                search_mask |= filtered[title_col].astype(str).str.contains(
                    search, case=False, na=False
                )

            if company_col:
                search_mask |= filtered[company_col].astype(str).str.contains(
                    search, case=False, na=False
                )

            filtered = filtered[search_mask]

        f1, f2, f3 = st.columns(3)

        if country_col:
            countries = sorted(
                jobs_df[country_col].dropna().astype(str).unique()
            )

            selected_country = f1.selectbox(
                "Country",
                ["All"] + countries
            )

            if selected_country != "All":
                filtered = filtered[
                    filtered[country_col].astype(str) == selected_country
                ]

        roles = sorted(jobs_df["dashboard_role"].unique())

        selected_role = f2.selectbox(
            "Job Role",
            ["All"] + roles
        )

        if selected_role != "All":
            filtered = filtered[
                filtered["dashboard_role"] == selected_role
            ]

        if level_col:
            levels = sorted(
                jobs_df[level_col].dropna().astype(str).unique()
            )

            selected_level = f3.selectbox(
                "Job Level",
                ["All"] + levels
            )

            if selected_level != "All":
                filtered = filtered[
                    filtered[level_col].astype(str) == selected_level
                ]

        st.write(f"**{len(filtered):,} matching job postings found**")

        display_columns = []

        for col in [
            title_col,
            company_col,
            country_col,
            location_col,
            level_col,
            type_col,
            skills_col
        ]:
            if col and col in filtered.columns and col not in display_columns:
                display_columns.append(col)

        if display_columns:
            st.dataframe(
                filtered[display_columns],
                width="stretch",
                hide_index=True
            )

        st.download_button(
            "⬇️ Download Filtered Jobs CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            "careeriq_filtered_jobs.csv",
            "text/csv"
        )
        add_excel_download(
            filtered,
            "careeriq_filtered_jobs.xlsx",
            "Download Jobs Excel"
        )
        add_pdf_download(
            filtered,
            "Job Postings Report",
            "Filtered job postings from the CareerIQ global job market dataset.",
            "careeriq_job_postings.pdf"
        )
        st.divider()

        st.subheader("View Job Details")

        if title_col and not filtered.empty:

            selected_index = st.selectbox(
                "Select a job",
                filtered.index,
                format_func=lambda idx: clean_text(
                    filtered.loc[idx, title_col]
                )
            )

            selected_job = filtered.loc[selected_index]

            st.markdown(
                f"### {clean_text(selected_job[title_col])}"
            )

            if company_col:
                st.write("**Company:**", clean_text(selected_job[company_col]))

            if country_col:
                st.write("**Country:**", clean_text(selected_job[country_col]))

            if location_col:
                st.write("**Location:**", clean_text(selected_job[location_col]))

            if level_col:
                st.write("**Job Level:**", clean_text(selected_job[level_col]))

            if skills_col:
                st.write("**Required Skills:**", clean_text(selected_job[skills_col]))

            if description_col:
                st.subheader("Job Description")
                st.write(clean_text(selected_job[description_col]))

            if link_col:
                link = clean_text(selected_job[link_col])

                if link.startswith("http://") or link.startswith("https://"):
                    st.link_button("Open Original Job Posting", link)

# --------------------------------------------------
# PAGE 3: SKILL DEMAND ANALYSIS
# --------------------------------------------------

elif page == "Skill Demand Analysis":

    st.title("📊 Global Skill Demand Analysis")

    if skill_df.empty:
        st.warning(
            "Skill analysis file not found. "
            "Run the global skill analyzer script first."
        )

    else:

        skill_col = find_column(
            skill_df,
            ["skill", "extracted_skill", "skills"]
        )

        count_col = find_column(
            skill_df,
            ["job_count", "count", "total_jobs"]
        )

        demand_col = find_column(
            skill_df,
            ["demand_percentage", "percentage", "demand"]
        )

        st.subheader("Most In-Demand Skills")

        if skill_col and count_col:

            chart_df = skill_df.sort_values(
                count_col,
                ascending=False
            ).head(20)

            fig = px.bar(
                chart_df,
                x=count_col,
                y=skill_col,
                orientation="h",
                title="Top 20 In-Demand Skills",
                labels={
                    count_col: "Number of Job Postings",
                    skill_col: "Skill"
                }
            )

            fig.update_layout(yaxis={"categoryorder": "total ascending"})

            st.plotly_chart(fig, width="stretch")

        if demand_col:
            st.subheader("Skill Demand Percentages")

            if skill_col:
                st.dataframe(
                    skill_df.sort_values(
                        demand_col,
                        ascending=False
                    ),
                    width="stretch",
                    hide_index=True
                )

        st.download_button(
            "⬇️ Download Skill Demand CSV",
            skill_df.to_csv(index=False).encode("utf-8"),
            "careeriq_skill_demand.csv",
            "text/csv"
        )
        add_excel_download(
            skill_df,
            "careeriq_skill_demand.xlsx",
            "Download Skill Analysis Excel"
        )
        add_pdf_download(
            skill_df,
            "Global Skill Demand Report",
            "Analysis of the most in-demand skills across job postings.",
            "careeriq_skill_demand.pdf"
        )
# --------------------------------------------------
# PAGE 4: COUNTRY COMPARISON
# --------------------------------------------------

elif page == "Country Comparison":

    st.title("🌍 Country-Wise Skill Comparison")

    if country_skill_df.empty:
        st.warning("Country skill analysis file not found.")

    else:

        country_field = find_column(
            country_skill_df,
            ["search_country", "country"]
        )

        skill_field = find_column(
            country_skill_df,
            ["skill", "extracted_skill"]
        )

        demand_field = find_column(
            country_skill_df,
            ["demand_percentage", "percentage", "job_count", "count"]
        )

        if country_field and skill_field and demand_field:

            selected_countries = st.multiselect(
                "Select Countries",
                sorted(
                    country_skill_df[country_field]
                    .dropna()
                    .astype(str)
                    .unique()
                ),
                default=sorted(
                    country_skill_df[country_field]
                    .dropna()
                    .astype(str)
                    .unique()
                )
            )

            filtered = country_skill_df[
                country_skill_df[country_field].astype(str).isin(
                    selected_countries
                )
            ]

            fig = px.bar(
                filtered,
                x=skill_field,
                y=demand_field,
                color=country_field,
                barmode="group",
                title="Skill Demand Across Countries"
            )

            st.plotly_chart(fig, width="stretch")

            st.dataframe(
                filtered,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Country Comparison CSV",
                filtered.to_csv(index=False).encode("utf-8"),
                "careeriq_country_skill_comparison.csv",
                "text/csv"
            )
            add_excel_download(
                filtered,
                "careeriq_country_comparison.xlsx",
                "Download Country Excel"
            )
            add_pdf_download(
                filtered,
                "Country Skill Comparison Report",
                "Comparison of job skill demand across selected countries.",
                "careeriq_country_comparison.pdf"
            )
        else:
            st.dataframe(country_skill_df, width="stretch")

# --------------------------------------------------
# PAGE 5: ROLE COMPARISON
# --------------------------------------------------

elif page == "Role Comparison":

    st.title("💼 Job Role Skill Comparison")

    if role_df.empty:
        st.warning("Role comparison file not found.")

    else:

        role_field = find_column(
            role_df,
            ["role_category", "job_role", "role"]
        )

        skill_field = find_column(
            role_df,
            ["skill", "extracted_skill"]
        )

        demand_field = find_column(
            role_df,
            ["demand_percentage", "percentage", "job_count", "count"]
        )

        if role_field:

            selected_roles = st.multiselect(
                "Select Job Roles",
                sorted(
                    role_df[role_field]
                    .dropna()
                    .astype(str)
                    .unique()
                ),
                default=sorted(
                    role_df[role_field]
                    .dropna()
                    .astype(str)
                    .unique()
                )
            )

            filtered = role_df[
                role_df[role_field].astype(str).isin(selected_roles)
            ]

            if skill_field and demand_field:

                fig = px.bar(
                    filtered,
                    x=skill_field,
                    y=demand_field,
                    color=role_field,
                    barmode="group",
                    title="Required Skills by Job Role"
                )

                st.plotly_chart(fig, width="stretch")

            st.dataframe(
                filtered,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "⬇️ Download Role Comparison CSV",
                filtered.to_csv(index=False).encode("utf-8"),
                "careeriq_role_comparison.csv",
                "text/csv"
            )
            add_excel_download(
                filtered,
                "careeriq_role_comparison.xlsx",
                "Download Role Excel"
            )
            add_pdf_download(
                filtered,
                "Job Role Comparison Report",
                "Comparison of required skills across different job roles.",
                "careeriq_role_comparison.pdf"
            )
        else:
            st.dataframe(role_df, width="stretch")

# --------------------------------------------------
# PAGE 6: JOB MARKET CLUSTERING
# --------------------------------------------------

elif page == "Job Market Clustering":

    st.title("🧠 Job Market Clustering")

    st.write(
        "Discover groups of similar job postings using "
        "TF-IDF and K-Means clustering."
    )

    if cluster_df.empty:

        st.warning(
            "Clustering results are not available yet. "
            "Run: python src/job_clustering.py"
        )

    else:

        cluster_field = find_column(
            cluster_df,
            ["cluster", "cluster_label", "cluster_id"]
        )

        cluster_title = find_column(
            cluster_df,
            ["job_title", "title"]
        )

        cluster_country = find_column(
            cluster_df,
            ["search_country", "country"]
        )

        cluster_description = find_column(
            cluster_df,
            ["job_summary", "description", "job_description"]
        )

        if cluster_field:

            clusters = sorted(
                cluster_df[cluster_field].dropna().unique(),
                key=lambda value: str(value)
            )

            selected_cluster = st.selectbox(
                "Select Cluster",
                ["All"] + list(clusters)
            )

            filtered = cluster_df.copy()

            if selected_cluster != "All":
                filtered = filtered[
                    filtered[cluster_field] == selected_cluster
                ]

            if cluster_country:

                countries = sorted(
                    filtered[cluster_country]
                    .dropna()
                    .astype(str)
                    .unique()
                )

                selected_country = st.selectbox(
                    "Filter by Country",
                    ["All"] + countries
                )

                if selected_country != "All":
                    filtered = filtered[
                        filtered[cluster_country].astype(str)
                        == selected_country
                    ]

            a, b = st.columns(2)

            a.metric(
                "Number of Clusters",
                cluster_df[cluster_field].nunique()
            )

            b.metric(
                "Jobs in Current Selection",
                len(filtered)
            )

            st.subheader("Cluster Visualization")

            if CLUSTER_IMAGE_PATH.exists():
                st.image(
                    str(CLUSTER_IMAGE_PATH),
                    width="stretch"
                )
            else:
                st.info(
                    "Clustering chart not found. "
                    "Check reports/job_clustering.png."
                )

            st.subheader("Cluster Job Postings")

            display_cols = [
                col for col in [
                    cluster_title,
                    cluster_country,
                    cluster_description,
                    cluster_field
                ]
                if col and col in filtered.columns
            ]

            if display_cols:
                st.dataframe(
                    filtered[display_cols],
                    width="stretch",
                    hide_index=True
                )
            else:
                st.dataframe(filtered, width="stretch")

            st.download_button(
                "⬇️ Download Clustering Results",
                filtered.to_csv(index=False).encode("utf-8"),
                "careeriq_clustering_results.csv",
                "text/csv"
            )
            add_excel_download(
                filtered,
                "careeriq_clustering.xlsx",
                "Download Clustering Excel"
            )
            add_pdf_download(
                filtered,
                "Job Market Clustering Report",
                "Job postings grouped using TF-IDF and K-Means clustering.",
                "careeriq_clustering.pdf"
            )
        else:
            st.error(
                "Cluster column not found in clustering results."
            )
            st.dataframe(cluster_df, width="stretch")

# --------------------------------------------------
# PAGE 7: JOB SENIORITY ANALYSIS
# --------------------------------------------------

elif page == "Job Seniority Analysis":

    st.title("📈 Job Seniority Analysis")

    st.write(
        "Understand the distribution of job seniority levels "
        "across countries and job roles."
    )

    st.info(
        "This analysis uses the dataset's available job-level "
        "categories. It does not represent actual years of experience."
    )

    if experience_df.empty:

        st.warning(
            "Seniority analysis file not found. "
            "Run: python src/experience_analysis.py"
        )

    else:

        level_field = find_column(
            experience_df,
            ["job_level", "experience_level", "level"]
        )

        count_field = find_column(
            experience_df,
            ["job_count", "count", "total_jobs", "records"]
        )

        percentage_field = find_column(
            experience_df,
            ["percentage", "job_percentage", "share"]
        )

        country_field = find_column(
            experience_df,
            ["search_country", "country"]
        )

        role_field = find_column(
            experience_df,
            ["role_category", "job_role", "role"]
        )

        st.subheader("Seniority Distribution Chart")

        if EXPERIENCE_IMAGE_PATH.exists():

            st.image(
                str(EXPERIENCE_IMAGE_PATH),
                width="stretch"
            )

        # Overall seniority table and chart
        if level_field and count_field:

            overall = experience_df.copy()

            if country_field:
                overall = overall[
                    overall[country_field].isna()
                    | (overall[country_field].astype(str).str.lower() == "all")
                ]

            if role_field:
                overall = overall[
                    overall[role_field].isna()
                    | (overall[role_field].astype(str).str.lower() == "all")
                ]

            if overall.empty:
                overall = experience_df.copy()

            st.subheader("Job Level Distribution")

            fig = px.bar(
                overall,
                x=level_field,
                y=count_field,
                color=level_field,
                title="Number of Jobs by Seniority Level"
            )

            st.plotly_chart(fig, width="stretch")

            st.dataframe(
                overall,
                width="stretch",
                hide_index=True
            )

        else:

            st.dataframe(
                experience_df,
                width="stretch",
                hide_index=True
            )

        # Country-wise seniority
        if country_field and level_field and count_field:

            st.divider()
            st.subheader("Seniority by Country")

            country_data = experience_df[
                experience_df[country_field].notna()
                & (
                    experience_df[country_field].astype(str).str.lower()
                    != "all"
                )
            ]

            if not country_data.empty:

                fig = px.bar(
                    country_data,
                    x=country_field,
                    y=count_field,
                    color=level_field,
                    barmode="group",
                    title="Job Seniority Across Countries"
                )

                st.plotly_chart(fig, width="stretch")

                st.dataframe(
                    country_data,
                    width="stretch",
                    hide_index=True
                )

        # Role-wise seniority
        if role_field and level_field and count_field:

            st.divider()
            st.subheader("Seniority by Job Role")

            role_data = experience_df[
                experience_df[role_field].notna()
                & (
                    experience_df[role_field].astype(str).str.lower()
                    != "all"
                )
            ]

            if not role_data.empty:

                fig = px.bar(
                    role_data,
                    x=role_field,
                    y=count_field,
                    color=level_field,
                    barmode="group",
                    title="Seniority Distribution by Job Role"
                )

                st.plotly_chart(fig, width="stretch")

                st.dataframe(
                    role_data,
                    width="stretch",
                    hide_index=True
                )

        st.download_button(
            "⬇️ Download Seniority Analysis CSV",
            experience_df.to_csv(index=False).encode("utf-8"),
            "careeriq_seniority_analysis.csv",
            "text/csv"
        )
        add_excel_download(
            experience_df,
            "careeriq_seniority.xlsx",
            "Download Seniority Excel"
        )
        add_pdf_download(
            experience_df,
            "Job Seniority Report",
            "Analysis of available job seniority categories across the dataset.",
            "careeriq_seniority.pdf"
        )
# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CareerIQ | AI-Powered Job Market Intelligence & Skill Gap Analyzer"
)

st.caption(
    "Data Science Project | Python • Streamlit • NLP • Machine Learning • RAG"
)
