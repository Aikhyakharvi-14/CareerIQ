# CareerIQ – AI-Powered Job Market Intelligence and Skill Gap Analyzer

<p align="center">
  <strong>Turning Job Market Data into Career Intelligence</strong>
</p>

CareerIQ is an AI-powered job market intelligence and skill gap analysis platform developed using Python and Machine Learning. It analyzes job postings across multiple countries to identify in-demand technical skills, compare industry requirements across job roles, and help candidates understand the skills they need to improve.

The platform combines Natural Language Processing (NLP), Machine Learning, Semantic Similarity, Resume Parsing, and Retrieval-Augmented Generation (RAG) to provide data-driven career insights through an interactive Streamlit dashboard.

---

## 🚀 Key Features

### 1. Job Market Intelligence Dashboard
- Interactive job market overview.
- Explore job postings across multiple countries.
- Filter job opportunities by role and country.
- View job market trends and distributions.

### 2. Skill Demand Analysis
- Extract technical skills from job descriptions using NLP.
- Identify the most demanded technical skills.
- Calculate skill demand percentages.
- Compare skill requirements across countries.

### 3. Job Role Comparison
- Compare skill requirements for different job roles.
- Analyze Data Analyst, Data Scientist, Machine Learning Engineer, and Data Engineer roles.
- Identify role-specific technical skills.

### 4. Job Market Clustering
- Apply TF-IDF vectorization and K-Means clustering.
- Group similar job descriptions.
- Identify common patterns in job requirements.

### 5. Resume Analyzer and Skill Gap Detection
- Upload resumes in PDF and DOCX formats.
- Extract contact information, education, certifications, projects, and skills.
- Compare candidate skills with selected job-role requirements.
- Use Sentence Transformers for semantic skill matching.
- Identify matched and missing skills.
- Generate personalized learning roadmaps.

### 6. AI Job Market Assistant
- Ask questions about job market requirements.
- Retrieve relevant job descriptions from the vector database.
- Generate context-based answers using Retrieval-Augmented Generation (RAG).
- Use a locally running Qwen 2.5 model through Ollama.

### 7. Data Export and Reporting
- Download analysis results in CSV format.
- Export data to Excel.
- Generate PDF reports.
- View interactive visualizations and analytical reports.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Dashboard | Streamlit |
| Data Processing | Pandas, NumPy |
| Data Visualization | Plotly, Matplotlib |
| NLP | spaCy, NLTK |
| Machine Learning | Scikit-learn, K-Means |
| Semantic Matching | Sentence Transformers |
| Resume Processing | PyMuPDF, python-docx |
| Vector Database | ChromaDB |
| Generative AI | Ollama, Qwen 2.5 (1.5B) |
| RAG Implementation | Python, Embeddings, ChromaDB |
| Excel Export | OpenPyXL |
| PDF Reporting | ReportLab |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |
| Deployment | Streamlit Community Cloud (planned) |

---

## 📊 Dataset Information

CareerIQ uses job-posting datasets from multiple countries to analyze job market requirements.

**Countries covered:**
- United States
- United Kingdom
- Canada
- India
- Australia

The combined dataset contains approximately **12,596 job postings**.

**Dataset sources:**
- [Data Science Job Postings and Skills – Kaggle](https://www.kaggle.com/datasets/asaniczka/data-science-job-postings-and-skills)
- [Naukri.com Job Sample Dataset – Kaggle](https://www.kaggle.com/datasets/PromptCloudHQ/jobs-on-naukricom)

**Dataset limitation:** The Naukri dataset contains historical job postings from 2015–2017. It is used for historical analysis and should not be interpreted as representing current Indian job market demand.

---

## 🖥️ Project Screenshots

Screenshots will be added here to demonstrate the application's interface and functionality.

### Main Dashboard
<!-- Add your main dashboard screenshot here -->
![CareerIQ Main Dashboard]("C:\Users\ACER\OneDrive\Pictures\Screenshots\Screenshot 2026-12-01 162406.png")

### Skill Demand Analysis
<!-- Add your skill demand screenshot here -->
![Skill Demand Analysis](screenshots/skill_demand.png)

### Resume Analyzer
<!-- Add your resume analyzer screenshot here -->
![Resume Analyzer](screenshots/resume_analyzer.png)

### AI Job Market Assistant
<!-- Add your AI assistant screenshot here -->
![AI Job Market Assistant](screenshots/ai_assistant.png)

---

## 📁 Project Structure

```text
CareerIQ/
│
├── app.py
├── resume_app.py
├── requirements.txt
├── README.md
│
├── pages/
│   ├── 3_AI_Job_Market_Assistant.py
│   └── 8_Resume_Analyzer.py
│
├── src/
│   ├── eda.py
│   ├── excel_export.py
│   ├── experience_analysis.py
│   ├── job_clustering.py
│   ├── merge_global_data.py
│   ├── pdf_report.py
│   ├── preprocess.py
│   ├── preprocess_india.py
│   ├── rag_engine.py
│   ├── resume_information.py
│   ├── resume_parser.py
│   ├── roadmap.py
│   ├── semantic_matcher.py
│   ├── skill_analyzer.py
│   └── skill_extractor.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│
├── tests/
│
└── .streamlit/
    └── config.toml
```

---

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Visual Studio Code
- Ollama for the local AI assistant

### Step 1: Clone the Repository

```bash
git clone https://github.com/Aikhyakharvi-14/CareerIQ.git
cd CareerIQ
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Prepare the Dataset

Download the required datasets from the sources listed above, subject to their licensing terms.

Place the raw CSV files in:

```text
data/raw/
```

Run the preprocessing and analysis scripts as required to generate the processed datasets.

### Step 5: Configure the Local AI Model

Install Ollama and download the model:

```bash
ollama pull qwen2.5:1.5b
```

Ensure the Ollama service is running before using the AI Job Market Assistant.

### Step 6: Launch CareerIQ

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access CareerIQ.

---

## 🧪 Testing

CareerIQ includes test scripts for:
- Semantic skill matching.
- Excel report generation.
- PDF report generation.

Run the tests using:

```bash
pytest tests/
```

---

## 🔮 Future Enhancements

- Integration with regularly updated job-market datasets.
- Real-time job data collection through permitted APIs.
- Improved skill extraction and classification.
- More advanced career recommendations.
- Expanded resume analysis and personalized learning paths.
- Cloud deployment and improved application scalability.

---

## ⚠️ Limitations

- Historical Indian job postings are not representative of the current job market.
- Job-market insights depend on dataset coverage and quality.
- Salary and actual years-of-experience analysis are not available because the collected dataset does not contain those fields.
- Semantic matching provides an approximate comparison and does not guarantee employment suitability.
- The AI assistant's responses depend on the retrieved job data and local language model.

---

## 👩‍💻 Developer

**Aikhya**

MSc Data Science Project

**Project:** CareerIQ – AI-Powered Job Market Intelligence and Skill Gap Analyzer

---

## 📜 License

A license has not yet been selected for this project. Dataset redistribution rights should be verified separately before publishing dataset files.

---

<p align="center">
  <strong>CareerIQ – Understand the Market. Identify Your Skills. Build Your Future.</strong>
</p>
