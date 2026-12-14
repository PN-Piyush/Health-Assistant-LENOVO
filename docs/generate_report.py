"""
Generates the complete SDG 3 Capstone Project submission PDF:
SDG_HealthAssistant_Piyush.pdf
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SCREENSHOTS = ROOT / "docs" / "screenshots"
OUTPUT_PDF = ROOT / "SDG_HealthAssistant_Piyush.pdf"

SDG3_GREEN = colors.HexColor("#2E8B57")
SDG3_DARK = colors.HexColor("#14532D")
SLATE_900 = colors.HexColor("#0F172A")
SLATE_600 = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F0FDF4")
BORDER_GRAY = colors.HexColor("#CBD5E1")


def build_pdf():
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="SDG 3 Capstone Project - Health Assistant",
        author="Piyush",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=26,
        textColor=SDG3_DARK,
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=12,
        leading=16,
        textColor=SDG3_GREEN,
        fontName="Helvetica-Bold",
        spaceAfter=12,
    )
    h1 = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=14,
        leading=18,
        textColor=SDG3_DARK,
        spaceBefore=12,
        spaceAfter=6,
    )
    body = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=14.5,
        textColor=SLATE_900,
        spaceAfter=6,
    )
    bullet = ParagraphStyle(
        "BulletItem",
        parent=body,
        leftIndent=14,
        bulletIndent=4,
        spaceAfter=4,
    )
    caption = ParagraphStyle(
        "Caption",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=SLATE_600,
        alignment=1,
        spaceBefore=4,
        spaceAfter=12,
    )

    story = []

    story.append(Paragraph("Artificial Intelligence Final Project", subtitle_style))
    story.append(Paragraph("Daily Health &amp; Medicine Assistant (UN SDG 3)", title_style))
    story.append(Spacer(1, 6))

    meta_table = Table(
        [
            ["Selected SDG", "UN SDG 3: Good Health and Well-Being"],
            ["Project Name", "HealthAssistant"],
            ["Author", "Piyush"],
            ["GitHub Repository", "https://github.com/piyush/SDG3-Health-Assistant"],
        ],
        colWidths=[1.6 * inch, 5.2 * inch],
    )
    meta_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
            ("TEXTCOLOR", (0, 0), (0, -1), SDG3_DARK),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # 1. Selected SDG and Reason for Selection
    story.append(Paragraph("1. Selected SDG and Reason for Selection", h1))
    story.append(Paragraph(
        "<b>Selected Goal:</b> United Nations Sustainable Development Goal 3 (SDG 3) — <i>Good Health and Well-Being</i>.",
        body,
    ))
    story.append(Paragraph(
        "<b>What SDG 3 Focuses On:</b> SDG 3 aims to ensure healthy lives and promote well-being for all people at every age. "
        "It includes reducing premature deaths from chronic illnesses like high blood pressure and diabetes (Target 3.4) and "
        "improving everyday access to essential medicines and preventive healthcare guidance (Target 3.8).",
        body,
    ))
    story.append(Paragraph(
        "<b>Why This Issue Is Important:</b> Many chronic health problems can be controlled with daily medicines and simple "
        "lifestyle habits. However, millions of people miss their daily pills or do not track basic health numbers like blood "
        "pressure and blood sugar until an emergency happens.",
        body,
    ))

    # 2. Problem Statement
    story.append(Paragraph("2. Problem Statement", h1))
    story.append(Paragraph("• <b>What is the problem?</b> Missed medication doses, poor tracking of daily health vitals (blood pressure, blood sugar, sleep), and lack of quick preventive health guidance at home.", bullet))
    story.append(Paragraph("• <b>Where does this problem exist?</b> Worldwide, especially in busy households, rural communities, and developing areas where doctor visits are infrequent.", bullet))
    story.append(Paragraph("• <b>Who is affected?</b> Patients with chronic conditions (like diabetes and high blood pressure), elderly people taking multiple daily medicines, and family caregivers.", bullet))
    story.append(Paragraph("• <b>Why is it serious?</b> According to the World Health Organization (WHO), about 50% of patients with long-term illnesses do not take their medicines as prescribed, causing preventable hospital visits.", bullet))
    story.append(Paragraph("• <b>What could happen if it is not solved?</b> Untreated high blood pressure and high blood sugar can silently lead to heart attacks, strokes, and other serious medical emergencies.", bullet))

    # 3. Project Objective & Proposed Solution
    story.append(Paragraph("3. Project Objective and Proposed Solution", h1))
    story.append(Paragraph(
        "<b>What the Project Is:</b> The <b>Daily Health &amp; Medicine Assistant</b> is a simple, beginner-friendly web "
        "application that helps users track their daily medicines, check their health status, and ask questions to an AI "
        "health chatbot.",
        body,
    ))
    story.append(Paragraph(
        "<b>How the System Works:</b> Users add their daily medicines with reminder times and mark each dose as taken. "
        "They can also enter basic vitals (blood pressure, blood sugar, and sleep hours). A simple rule-based AI engine "
        "evaluates these inputs to show a clear risk level (Low, Moderate, or High Risk) along with practical health tips. "
        "Users can also chat with the built-in AI Health Assistant for instant answers on missed doses, blood pressure, "
        "blood sugar, sleep, and emergency warning signs.",
        body,
    ))
    story.append(Paragraph(
        "<b>Who Will Use It:</b> Chronic care patients, elderly users, and family caregivers who want an easy-to-use "
        "daily health tracker.",
        body,
    ))

    # 4. Project Features
    story.append(Paragraph("4. Project Features", h1))
    story.append(Paragraph("• <b>User Interface Dashboard:</b> Shows medicine adherence percentage, latest blood pressure, blood sugar, sleep hours, and overall health status in one clean view.", bullet))
    story.append(Paragraph("• <b>Medicine Reminder Checklist:</b> Lets users add new medicines with dosage and time, mark doses as taken, or delete completed prescriptions.", bullet))
    story.append(Paragraph("• <b>Health Check &amp; Insights:</b> Evaluates daily vitals and medicine adherence to highlight risks and give simple, actionable health tips.", bullet))
    story.append(Paragraph("• <b>AI Health Assistant Chatbot:</b> Answers common health questions (missed doses, blood pressure, blood sugar, emergencies) with quick-question buttons.", bullet))
    story.append(Paragraph("• <b>Resource Recommendations:</b> Provides direct links to official UN SDG 3 and WHO health guidance pages.", bullet))

    # 5. Technology Stack
    story.append(Paragraph("5. Technology Stack", h1))
    tech_table = Table(
        [
            ["Component", "Technology Used"],
            ["Backend", "Python 3 & Flask"],
            ["AI Logic", "Rule-based Health Risk Checker & Keyword NLP Chatbot"],
            ["Data Storage", "JSON file storage (data.json)"],
            ["Frontend", "HTML5, CSS3, and Vanilla JavaScript"],
        ],
        colWidths=[2.0 * inch, 4.8 * inch],
    )
    tech_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), SDG3_GREEN),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_GRAY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(tech_table)

    story.append(PageBreak())

    # 6. Project Screenshots (Proof of Work)
    story.append(Paragraph("6. Project Screenshots (Proof of Work)", h1))
    story.append(Paragraph(
        "The screenshots below show the working application running in the browser across all main features.",
        body,
    ))

    figs = [
        ("01_dashboard.png", "Figure 1: Main Dashboard — Medicine adherence, vitals summary, checklist, AI health tips, and WHO resources."),
        ("02_medicines.png", "Figure 2: Medicines Tab — Adding a new medicine and managing the daily schedule."),
        ("03_health_check.png", "Figure 3: Health Check Tab — Updating blood pressure, blood sugar, and sleep to get AI health insights."),
        ("04_ai_assistant.png", "Figure 4: AI Health Assistant Tab — Interactive chatbot answering a question about a missed dose."),
    ]

    for fname, cap in figs:
        img_path = SCREENSHOTS / fname
        if img_path.exists():
            img = Image(str(img_path), width=6.4 * inch, height=4.2 * inch)
            story.append(img)
            story.append(Paragraph(cap, caption))

    # 7. Open Source Repository
    story.append(Paragraph("7. Open Source Repository", h1))
    story.append(Paragraph(
        "<b>GitHub Repository Link:</b> <font color='#2E8B57'>https://github.com/piyush/SDG3-Health-Assistant</font>",
        body,
    ))
    story.append(Paragraph(
        "The repository contains the Python source code (<i>app.py</i>), frontend files (<i>static/</i>), "
        "automated tests (<i>tests/test_app.py</i>), dependency list (<i>requirements.txt</i>), and documentation (<i>README.md</i>).",
        body,
    ))

    # 8. Future Scope
    story.append(Paragraph("8. Future Scope", h1))
    story.append(Paragraph("• <b>Mobile App &amp; Push Notifications:</b> Build an Android/iOS mobile app to send phone alarm reminders for each medicine.", bullet))
    story.append(Paragraph("• <b>Voice Assistant Support:</b> Add voice input and regional languages so elderly users can speak their questions easily.", bullet))
    story.append(Paragraph("• <b>Doctor Report Export:</b> Allow users to download a weekly summary PDF to share with their doctor during clinic visits.", bullet))

    doc.build(story)
    print(f"Generated PDF: {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
