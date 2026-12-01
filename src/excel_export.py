
from io import BytesIO
import pandas as pd


def create_excel_file(dataframes):
    """
    Create an Excel workbook containing multiple sheets.

    dataframes: dictionary of sheet names and pandas DataFrames.
    """
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        for sheet_name, df in dataframes.items():

            if df is not None and not df.empty:
                safe_name = str(sheet_name)[:31]
                df.to_excel(
                    writer,
                    sheet_name=safe_name,
                    index=False
                )

    output.seek(0)
    return output.getvalue()
