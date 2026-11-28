
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
from xml.sax.saxutils import escape


def generate_report(filename, result, gemini_result=None):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    # CUSTOM STYLES
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#283B75"),
        fontSize=18,
        spaceAfter=15
    )

    normal_style = styles["BodyText"]

    ai_style = ParagraphStyle(
        "AIAnalysis",
        parent=styles["BodyText"],
        leading=15,
        spaceAfter=8
    )

    # REPORT TITLE
    story.append(Paragraph(
        "LEGAL CONTRACT RISK AUDIT REPORT",
        title_style
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "<b>Contract:</b> " + escape(str(filename)),
        normal_style
    ))

    story.append(Spacer(1, 15))

    # OVERALL RISK
    story.append(Paragraph(
        "Overall Risk Assessment",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "<b>Risk Level:</b> " + escape(str(result.get("overall", "N/A"))),
        normal_style
    ))

    story.append(Paragraph(
        "<b>Risk Score:</b> " + escape(str(result.get("score", "N/A"))) + " / 100",
        normal_style
    ))

    story.append(Spacer(1, 20))

    # DETECTED RISKS
    story.append(Paragraph(
        "Detected Risks",
        styles["Heading2"]
    ))

    data = [["Risk", "Level", "Recommendation"]]

    for risk in result.get("risks", []):

        data.append([
            Paragraph(escape(str(risk.get("risk", "N/A"))), normal_style),
            Paragraph(escape(str(risk.get("level", "N/A"))), normal_style),
            Paragraph(
                escape(str(risk.get("recommendation", "N/A"))),
                normal_style
            )
        ])

    if len(data) == 1:
        data.append(["No risks detected", "-", "-"])

    table = Table(
        data,
        colWidths=[1.3 * inch, 0.8 * inch, 3.8 * inch],
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#283B75")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(table)

    story.append(Spacer(1, 20))

    # MISSING CLAUSES
    story.append(Paragraph(
        "Missing Clauses",
        styles["Heading2"]
    ))

    missing_clauses = result.get("missing", [])

    if missing_clauses:

        for item in missing_clauses:
            story.append(Paragraph(
                "• " + escape(str(item)),
                normal_style
            ))

    else:
        story.append(Paragraph(
            "No missing clauses detected by the initial screening.",
            normal_style
        ))

    story.append(Spacer(1, 20))

    # GEMINI AI ANALYSIS
    story.append(Paragraph(
        "Gemini AI Contract Analysis",
        styles["Heading2"]
    ))

    if gemini_result:

        # Convert AI response into safe PDF paragraphs
        for line in str(gemini_result).splitlines():

            line = line.strip()

            if line:
                story.append(Paragraph(
                    escape(line),
                    ai_style
                ))

            else:
                story.append(Spacer(1, 5))

    else:
        story.append(Paragraph(
            "Gemini AI analysis was not available for this report.",
            normal_style
        ))

    story.append(Spacer(1, 20))

    # DISCLAIMER
    story.append(Paragraph(
        "Disclaimer",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "This is an automated preliminary screening report, "
        "not legal advice. The identified risks and missing clauses "
        "should be reviewed by a qualified lawyer. AI-generated "
        "findings may require independent verification.",
        styles["Italic"]
    ))

    # BUILD PDF
    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()
