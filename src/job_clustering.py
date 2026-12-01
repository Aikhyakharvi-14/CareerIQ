
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD


# ==================================================
# 1. CONFIGURATION
# ==================================================

DATA_PATH = Path(
    "data/processed/careeriq_global_master.csv"
)

OUTPUT_PATH = Path(
    "data/processed/job_clustering_results.csv"
)

REPORT_PATH = Path(
    "reports/job_clustering.png"
)

N_CLUSTERS = 5


# ==================================================
# 2. LOAD DATASET
# ==================================================

print("\nCareerIQ Job Clustering Started!")
print("=" * 50)

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}"
    )

df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", len(df), "postings")


# ==================================================
# 3. PREPARE TEXT
# ==================================================

df["job_summary"] = (
    df["job_summary"]
    .fillna("")
    .astype(str)
)

df["job_title"] = (
    df["job_title"]
    .fillna("Unknown")
    .astype(str)
)

df["search_country"] = (
    df["search_country"]
    .fillna("Unknown")
    .astype(str)
)

# Remove empty descriptions

df = df[
    df["job_summary"].str.strip() != ""
].copy()

df = df.reset_index(drop=True)

if len(df) < N_CLUSTERS:
    raise ValueError(
        "Not enough job descriptions for clustering."
    )

print("Usable descriptions:", len(df))


# ==================================================
# 4. TF-IDF FEATURE EXTRACTION
# ==================================================

print("\nConverting descriptions into TF-IDF features...")

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=5000,
    min_df=2,
    max_df=0.95,
    ngram_range=(1, 2)
)

tfidf_matrix = vectorizer.fit_transform(
    df["job_summary"]
)

print("TF-IDF matrix shape:", tfidf_matrix.shape)


# ==================================================
# 5. K-MEANS CLUSTERING
# ==================================================

print("\nApplying K-Means clustering...")

kmeans = KMeans(
    n_clusters=N_CLUSTERS,
    random_state=42,
    n_init=10
)

df["cluster"] = kmeans.fit_predict(
    tfidf_matrix
)

print("Clustering completed!")


# ==================================================
# 6. EXTRACT CLUSTER KEYWORDS
# ==================================================

print("\nIdentifying cluster keywords...")

terms = vectorizer.get_feature_names_out()

cluster_keywords = {}

for cluster_number in range(N_CLUSTERS):

    center = kmeans.cluster_centers_[
        cluster_number
    ]

    top_indices = center.argsort()[-10:][::-1]

    keywords = [
        terms[index]
        for index in top_indices
    ]

    cluster_keywords[cluster_number] = ", ".join(
        keywords
    )

    print(
        f"\nCluster {cluster_number}:"
    )

    print(cluster_keywords[cluster_number])


# ==================================================
# 7. CREATE CLUSTER SUMMARY
# ==================================================

cluster_summary = (
    df.groupby("cluster")
    .agg(
        total_jobs=("job_title", "count"),
        countries=("search_country", "nunique")
    )
    .reset_index()
)

cluster_summary["top_keywords"] = (
    cluster_summary["cluster"]
    .map(cluster_keywords)
)

print("\nCLUSTER SUMMARY")

print(cluster_summary.to_string(index=False))


# ==================================================
# 8. SAVE RESULTS
# ==================================================

df["cluster_keywords"] = (
    df["cluster"].map(cluster_keywords)
)

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nClustering results saved:")
print(OUTPUT_PATH)


# ==================================================
# 9. VISUALIZE CLUSTERS
# ==================================================

print("\nGenerating cluster visualization...")

svd = TruncatedSVD(
    n_components=2,
    random_state=42
)

reduced_data = svd.fit_transform(
    tfidf_matrix
)

plot_df = pd.DataFrame({
    "Component 1": reduced_data[:, 0],
    "Component 2": reduced_data[:, 1],
    "Cluster": df["cluster"].astype(str)
})

plt.figure(figsize=(12, 7))

plt.scatter(
    plot_df["Component 1"],
    plot_df["Component 2"],
    c=df["cluster"],
    cmap="viridis",
    alpha=0.6,
    s=15
)

plt.title(
    "CareerIQ - Job Description Clusters"
)

plt.xlabel("TF-IDF Component 1")
plt.ylabel("TF-IDF Component 2")

plt.colorbar(
    label="Cluster"
)

plt.tight_layout()

REPORT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

plt.savefig(
    REPORT_PATH,
    dpi=300
)

plt.close()

print("Visualization saved:", REPORT_PATH)


# ==================================================
# 10. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 50)

print("CAREERIQ JOB CLUSTERING COMPLETED!")

print("Total jobs clustered:", len(df))

print("Number of clusters:", N_CLUSTERS)

print("Output file:", OUTPUT_PATH)

print("Visualization:", REPORT_PATH)

print("=" * 50)
