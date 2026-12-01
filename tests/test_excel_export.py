
import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from src.excel_export import create_excel_file

sample_data = pd.DataFrame({
    "Job Title": ["Data Analyst", "Data Scientist"],
    "Country": ["India", "United States"],
    "Required Skills": ["SQL, Excel", "Python, ML"]
})

excel_bytes = create_excel_file({
    "Job Postings": sample_data
})

output_path = PROJECT_ROOT / "test_careeriq_export.xlsx"

with open(output_path, "wb") as file:
    file.write(excel_bytes)

print("Excel export test completed successfully!")
print(f"File saved at: {output_path}")
