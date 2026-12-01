
from io import BytesIO
from datetime import datetime

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from reportlab.lib.utils import simpleSplit


def generate_pdf_report(title, summary, dataframe=None):

    buffer = BytesIO()

    page_size = landscape(A4)

    document = SimpleDocTemplate(
        buffer,
        pagesize=page_size,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    brand_style = ParagraphStyle(
        "Brand",
        parent=styles["Title"],
        fontSize=25,
        leading=30,
        textColor=colors.HexColor("#243B64"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=17,
        leading=22,
        textColor=colors.HexColor("#2878B5"),
        alignment=TA_CENTER,
        spaceAfter=12
    )

    summary_style = ParagraphStyle(
        "Summary",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        alignment=TA_LEFT,
        spaceAfter=8
    )

    cell_style = ParagraphStyle(
        "Cell",
        parent=styles["BodyText"],
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    )

    header_style = ParagraphStyle(
        "Header",
        parent=cell_style,
        textColor=colors.white,
        fontName="Helvetica-Bold"
    )

    content = []

    content.append(Paragraph("CAREERIQ", brand_style))
    content.append(
        Paragraph("AI-Powered Job Market Intelligence", summary_style)
    )
    content.append(Paragraph(title, title_style))

    generated_time = datetime.now().strftime("%d %B %Y, %I:%M %p")

    content.append(
        Paragraph(
            f"<b>Generated on:</b> {generated_time}",
            summary_style
        )
    )

    content.append(Spacer(1, 10))

    content.append(Paragraph("<b>Report Overview</b>", styles["Heading2"]))
    content.append(Paragraph(summary, summary_style))

    content.append(Spacer(1, 15))

    if dataframe is not None and not dataframe.empty:

        report_df = dataframe.head(30).fillna("")

        table_data = []

        headers = [
            Paragraph(str(column), header_style)
            for column in report_df.columns
        ]

        table_data.append(headers)

        for row in report_df.itertuples(index=False, name=None):

            formatted_row = [
                Paragraph(str(value)[:250], cell_style)
                for value in row
            ]

            table_data.append(formatted_row)

        available_width = page_size[0] - 36 * mm
        column_count = len(report_df.columns)

        column_width = available_width / column_count

        table = Table(
            table_data,
            colWidths=[column_width] * column_count,
            repeatRows=1
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#243B64")
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.35,
                    colors.HexColor("#D5DCE5")
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#EDF3F8")
                    ]
                ),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        content.append(
            Paragraph("Detailed Data", styles["Heading2"])
        )

        content.append(table)

    else:
        content.append(
            Paragraph("No data available for this report.", summary_style)
        )

    def add_footer(canvas, doc):

        canvas.saveState()

        width, height = page_size

        canvas.setStrokeColor(colors.HexColor("#D5DCE5"))
        canvas.line(18 * mm, 14 * mm, width - 18 * mm, 14 * mm)

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#667085"))

        canvas.drawString(
            18 * mm,
            9 * mm,
            "CareerIQ | AI-Powered Job Market Intelligence"
        )

        canvas.drawRightString(
            width - 18 * mm,
            9 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        content,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()
