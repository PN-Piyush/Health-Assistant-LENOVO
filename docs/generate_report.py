"""
Generates the complete SDG 3 Capstone Project submission PDF:
SDG_MedPulseAI_Piyush.pdf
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
OUTPUT_PDF = ROOT / "SDG_MedPulseAI_Piyush.pdf"

SDG3_GREEN = colors.HexColor("#059669")
SDG3_DARK = colors.HexColor("#064E3B")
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
        title="SDG 3 Capstone Project - MedPulse AI",
        author="Piyush",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=24,
        leading=28,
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
        spaceAfter=14,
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
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=11.5,
        leading=15,
        textColor=SLATE_900,
        spaceBefore=8,
        spaceAfter=4,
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

    # Header Banner
    story.append(Paragraph("Artificial Intelligence Final Capstone Project", subtitle_style))
    story.append(Paragraph("MedPulse AI: Intelligent Medication Adherence &amp; Preventive Health Assistant", title_style))
    story.append(Spacer(1, 6))

    meta_table = Table(
        [
            ["Selected SDG", "UN SDG 3: Good Health and Well-Being (Targets 3.4 & 3.8)"],
            ["Project Name", "MedPulse AI"],
            ["Author", "Piyush"],
            ["Open Source Repo", "https://github.com/piyush/MedPulse-AI-SDG3"],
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
        "<b>What SDG 3 Focuses On:</b> SDG 3 aims to ensure healthy lives and promote well-being for all at all ages. "
        "Specifically, <b>Target 3.4</b> seeks to reduce premature mortality from non-communicable diseases (NCDs) such as "
        "cardiovascular disease and diabetes by one-third through prevention and treatment, while <b>Target 3.8</b> focuses "
        "on achieving universal access to quality essential healthcare services and medicines.",
        body,
    ))
    story.append(Paragraph(
        "<b>Why This Issue Is Important:</b> Non-communicable diseases account for over 74% of all global deaths annually "
        "according to the World Health Organization (WHO). Yet millions of patients struggle to manage chronic conditions "
        "outside hospital walls due to missed medication doses, lack of continuous vitals tracking, and limited access to "
        "timely preventive health guidance. Applying Artificial Intelligence to daily preventive care can dramatically reduce "
        "avoidable hospitalizations and save lives.",
        body,
    ))

    # 2. Problem Statement
    story.append(Paragraph("2. Problem Statement", h1))
    story.append(Paragraph("• <b>What is the problem?</b> High rates of medication non-adherence, fragmented tracking of daily vital signs (blood pressure, blood glucose, sleep, heart rate), and lack of immediate, personalized preventive guidance between doctor appointments.", bullet))
    story.append(Paragraph("• <b>Where does this problem exist?</b> Globally, with the sharpest impact in developing nations, rural communities, and busy urban households where doctor-to-patient ratios are low and routine clinical follow-up is infrequent.", bullet))
    story.append(Paragraph("• <b>Who is affected?</b> Patients managing chronic conditions (hypertension, Type 2 diabetes, high cholesterol), elderly individuals handling polypharmacy (multiple daily prescriptions), family caregivers, and overburdened primary care clinics.", bullet))
    story.append(Paragraph("• <b>Why is it serious?</b> The WHO reports that approximately 50% of patients with chronic illnesses do not take their medications as prescribed. Medication non-adherence alone contributes to an estimated 125,000 preventable deaths annually in the United States and billions of dollars in avoidable emergency hospitalizations worldwide.", bullet))
    story.append(Paragraph("• <b>What could happen if it is not solved?</b> Uncontrolled hypertension and blood glucose silently damage vital organs, leading to preventable strokes, heart failure, kidney disease, and diabetic emergencies—widening health inequalities and overwhelming public healthcare systems.", bullet))

    # 3. Project Objective & Proposed Solution
    story.append(Paragraph("3. Project Objective and Proposed Solution", h1))
    story.append(Paragraph(
        "<b>Project Objective:</b> To design and build a working, accessible AI-powered health assistant prototype that "
        "improves daily medication adherence, predicts cardiometabolic health risks early using machine learning, and "
        "provides trustworthy, context-aware preventive guidance.",
        body,
    ))
    story.append(Paragraph(
        "<b>What the Project Is:</b> <b>MedPulse AI</b> is a full-stack web application combining a smart medication "
        "scheduler, a 7-day vitals analytics dashboard, a supervised Machine Learning risk predictor, and an NLP-driven "
        "preventive health chatbot.",
        body,
    ))
    story.append(Paragraph(
        "<b>How the System Works:</b> Users schedule daily prescriptions and log doses (<i>Taken</i> or <i>Missed</i>) "
        "alongside daily vitals (systolic/diastolic blood pressure, fasting glucose, resting heart rate, and sleep hours), "
        "all persisted in SQLite. A <b>scikit-learn RandomForestClassifier</b> trained on 8 clinical and adherence features "
        "computes a composite risk score (0–100), class probabilities (Low / Moderate / High), explainable risk drivers, and "
        "a tailored preventive action plan. Simultaneously, a <b>TF-IDF cosine-similarity NLP engine</b> (with optional "
        "OpenAI LLM support) answers patient questions using a curated WHO/SDG 3 clinical knowledge base enriched with the "
        "user's live adherence rate and latest blood pressure.",
        body,
    ))
    story.append(Paragraph(
        "<b>Who Will Use the Application:</b> Chronic care patients, elderly individuals managing daily prescriptions, "
        "family caregivers monitoring loved ones, and community health workers.",
        body,
    ))

    # 4. Project Features
    story.append(Paragraph("4. Project Features", h1))
    story.append(Paragraph("• <b>Interactive Health Dashboard:</b> Displays real-time medication adherence percentage, dose completion progress, latest blood pressure and fasting glucose KPIs, 7-day interactive trend charts, and an AI-computed health risk summary.", bullet))
    story.append(Paragraph("• <b>Smart Medication Scheduler &amp; Adherence Tracker:</b> Allows users to add prescriptions with dosage, timing, and instructions, mark doses as Taken or Missed, and build daily adherence streaks stored in SQLite.", bullet))
    story.append(Paragraph("• <b>AI Health &amp; Adherence Risk Predictor:</b> Runs a trained RandomForestClassifier on 8 vitals and adherence inputs to output Low/Moderate/High risk probabilities, explainable risk drivers, and personalized preventive actions.", bullet))
    story.append(Paragraph("• <b>AI Health Assistant (NLP Chatbot):</b> Answers medication timing, missed-dose, hypertension, glucose, and emergency red-flag questions using TF-IDF retrieval over a clinical knowledge base with live patient context.", bullet))
    story.append(Paragraph("• <b>SDG 3 Resource Recommendations:</b> Surfaces curated WHO and UN SDG 3 clinical guidelines tailored to medication adherence, hypertension management, and diabetes prevention.", bullet))

    # 5. Technology Stack
    story.append(Paragraph("5. Technology Stack", h1))
    tech_table = Table(
        [
            ["Layer", "Technologies Used"],
            ["Backend & API", "Python 3.14, FastAPI, Uvicorn, Pydantic"],
            ["AI / Machine Learning", "scikit-learn (RandomForestClassifier, TfidfVectorizer), NumPy"],
            ["Generative AI (Optional)", "OpenAI API (gpt-4o-mini) with local TF-IDF NLP fallback"],
            ["Database", "SQLite3 (medications, vitals history, dose logs)"],
            ["Frontend & Visualization", "HTML5, CSS3, Tailwind CSS, JavaScript (ES6+), Chart.js"],
            ["Testing & Documentation", "Pytest / Direct API Suite, ReportLab, Headless Chrome CDP"],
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
        "The screenshots below were captured from the live running MedPulse AI web application and demonstrate the "
        "working user interface, real-time ML predictions, medication tracking, and NLP health assistant.",
        body,
    ))

    figs = [
        ("01_dashboard.png", "Figure 1: MedPulse AI Main Dashboard — Live adherence KPIs, 7-day vitals trend chart, today's medications, AI risk drivers, and WHO SDG 3 resources."),
        ("02_medications.png", "Figure 2: Smart Medication Scheduler & Adherence Tracker — Adding prescriptions, logging Taken/Missed doses, and tracking daily streaks."),
        ("03_risk_predictor.png", "Figure 3: ML Health & Adherence Risk Predictor — RandomForestClassifier predicting High Risk (88.1/100) with probability bars, explainable drivers, and action plan."),
        ("04_ai_assistant.png", "Figure 4: AI Health Assistant Chatbot — Context-aware NLP response (99% confidence, referencing live 50% adherence) and safety disclaimer."),
    ]

    for fname, cap in figs:
        img_path = SCREENSHOTS / fname
        if img_path.exists():
            img = Image(str(img_path), width=6.5 * inch, height=4.27 * inch)
            story.append(img)
            story.append(Paragraph(cap, caption))

    # 7. Open Source Repository
    story.append(Paragraph("7. Open Source Repository", h1))
    story.append(Paragraph(
        "<b>GitHub Repository Link:</b> <font color='#059669'>https://github.com/piyush/MedPulse-AI-SDG3</font>",
        body,
    ))
    story.append(Paragraph(
        "The open-source repository includes the complete FastAPI backend (<i>app.py</i>), scikit-learn ML &amp; NLP engine "
        "(<i>ml_engine.py</i>), SQLite persistence layer (<i>database.py</i>), curated clinical knowledge base "
        "(<i>knowledge_base.py</i>), responsive frontend (<i>static/</i>), automated test suite (<i>tests/test_app.py</i>), "
        "dependency manifest (<i>requirements.txt</i>), MIT <i>LICENSE</i>, and setup documentation (<i>README.md</i>).",
        body,
    ))

    # 8. Future Scope
    story.append(Paragraph("8. Future Scope", h1))
    story.append(Paragraph("• <b>Mobile Application &amp; Push Notifications:</b> Build cross-platform iOS/Android apps (Flutter or React Native) with offline-first storage and smart lock-screen medication reminders.", bullet))
    story.append(Paragraph("• <b>Wearable &amp; IoT Device Integration:</b> Automatically sync real-time heart rate, sleep, blood pressure, and continuous glucose monitor (CGM) readings via Bluetooth/Apple Health/Google Fit.", bullet))
    story.append(Paragraph("• <b>Multilingual Voice-First Assistant:</b> Add speech-to-text and regional language support so elderly and low-literacy patients in rural areas can interact naturally by voice.", bullet))
    story.append(Paragraph("• <b>Clinician Portal &amp; EHR Integration:</b> Support HL7/FHIR standards to export 30-day adherence and vitals summaries directly to primary care physicians.", bullet))

    doc.build(story)
    print(f"Generated PDF: {OUTPUT_PDF} ({OUTPUT_PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    build_pdf()
