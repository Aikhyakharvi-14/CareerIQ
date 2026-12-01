
import pandas as pd
from pathlib import Path

print("CareerIQ Global Dataset Merge Started!")
print("-" * 45)

# Load both datasets
original = pd.read_csv(
    "data/processed/careeriq_master.csv"
)

india = pd.read_csv(
    "data/processed/careeriq_india.csv"
)

print("Original international postings:", len(original))
print("Indian postings:", len(india))

# Check required country labels
print("\nOriginal country values:")
print(original["search_country"].value_counts(dropna=False))

# Make sure both datasets have the same columns
all_columns = list(original.columns)

for column in india.columns:
    if column not in all_columns:
        all_columns.append(column)

original = original.reindex(columns=all_columns)
india = india.reindex(columns=all_columns)

# Combine datasets
global_data = pd.concat(
    [original, india],
    ignore_index=True
)

# Check for duplicate job IDs
duplicate_count = global_data["job_link"].duplicated().sum()

# Save as a new file; do not overwrite the original
output_path = Path(
    "data/processed/careeriq_global_master.csv"
)

global_data.to_csv(output_path, index=False)

print("\nGLOBAL DATASET MERGE COMPLETED!")
print("-" * 45)

print("Total postings:", len(global_data))
print("Duplicate job links:", duplicate_count)

print("\nCOUNTRY DISTRIBUTION")
print(global_data["search_country"].value_counts(dropna=False))

print("\nDATASET SHAPE")
print(global_data.shape)

print("\nMissing job summaries:")
print(global_data["job_summary"].isna().sum())

print("\nSaved to:", output_path)
