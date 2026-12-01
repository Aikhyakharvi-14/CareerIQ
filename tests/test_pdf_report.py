
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from src.pdf_report import generate_pdf_report

sample_data = pd.DataFrame({
    "Job Role": ["Data Analyst", "Data Scientist"],
    "Country": ["India", "United States"],
    "Skills": ["SQL, Excel", "Python, Machine Learning"]
})

pdf_data = generate_pdf_report(
    title="Job Market Analysis Report",
    summary="This report presents sample CareerIQ job market insights.",
    dataframe=sample_data
)

output_file = PROJECT_ROOT / "test_careeriq_report.pdf"

with open(output_file, "wb") as file:
    file.write(pdf_data)

print("PDF report generated successfully!")
print(f"Saved at: {output_file}")
