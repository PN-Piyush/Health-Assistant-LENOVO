# MedPulse AI — SDG 3: Good Health and Well-Being

An AI-powered **Medication Adherence, Vitals Risk Prediction, and Preventive Health Assistant** built for the **United Nations Sustainable Development Goal 3 (Good Health and Well-Being)**.

## Problem Statement
Globally, ~50% of patients with chronic conditions (such as hypertension and diabetes) do not take medications as prescribed, and fragmented vitals tracking between clinic visits leads to preventable hospitalizations and premature mortality (WHO). **MedPulse AI** bridges this gap with an intelligent, accessible daily health companion.

## Key Features
- **Interactive Health Dashboard**: Live medication adherence rate, dose completion progress, 7-day blood pressure & fasting glucose trend charts, and adherence streaks.
- **Smart Medication Scheduler & Tracker**: Add daily prescriptions, log doses (`Taken` / `Missed`), and maintain adherence streaks backed by SQLite.
- **ML Health & Adherence Risk Predictor**: Uses a `scikit-learn` `RandomForestClassifier` trained on clinical vitals and adherence metrics to predict `Low`, `Moderate`, or `High` risk with explainable risk drivers and personalized action plans.
- **AI Health Assistant (NLP + Optional LLM)**: TF-IDF cosine-similarity retriever over a curated SDG 3 / WHO clinical knowledge base (with optional `OPENAI_API_KEY` enhancement) providing context-aware medication and preventive guidance.
- **SDG 3 Resource Recommendations**: Direct links to WHO and UN SDG 3 clinical guidelines.

## Technology Stack
- **Backend**: Python, FastAPI, Uvicorn, SQLite
- **AI / Machine Learning**: `scikit-learn` (`RandomForestClassifier`, `TfidfVectorizer`), NumPy, optional OpenAI API
- **Frontend**: HTML5, CSS3, Tailwind CSS, JavaScript (ES6+), Chart.js
- **Testing & Reporting**: Pytest, ReportLab

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the application
python app.py
```

Open **http://127.0.0.1:8000** in your browser.

### Optional LLM Mode
To enable GPT-4o-mini responses in the AI Health Assistant, set:
```bash
set OPENAI_API_KEY=your_api_key_here
```
Without an API key, MedPulse AI runs 100% locally using its built-in TF-IDF NLP engine.

## Running Tests
```bash
python -m pytest -v
```

## Project Structure
```
SDG/
├── app.py                     # FastAPI server & REST API
├── ml_engine.py               # RandomForest risk predictor & TF-IDF NLP assistant
├── database.py                # SQLite persistence & demo data seeding
├── knowledge_base.py          # Curated SDG 3 / WHO clinical knowledge base
├── static/                    # Responsive web dashboard (HTML/CSS/JS)
├── tests/                     # Automated pytest suite
├── docs/                      # Report generator & captured screenshots
├── SDG_MedPulseAI_Piyush.pdf  # Complete capstone submission document
└── requirements.txt
```
