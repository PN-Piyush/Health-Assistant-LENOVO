# Daily Health & Medicine Assistant (UN SDG 3: Good Health and Well-Being)

A simple, beginner-friendly Python web application for tracking daily medicines, vitals, health trends, and general health questions.

## Features
- **Dashboard**: View medicine adherence %, blood pressure, blood sugar, sleep hours, and cautious clinical observations.
- **Medicine Tracker**: Add daily medicines with dosage and reminder time, mark doses as Taken or Pending, or delete them.
- **Health Check**: Log blood pressure, blood sugar, and sleep hours into SQLite (`health.db`).
- **Trends**: Interactive Chart.js graphs for blood pressure, fasting blood sugar (with 100 and 126 mg/dL thresholds), medicine adherence %, and sleep hours over the last 14 entries.
- **AI Health Assistant**: Powered by Google Gemini (`google-genai`) with strict medical safety guardrails, emergency keyword pre-checks, and automatic fallback to a built-in keyword responder ("Basic mode") if no API key is set or a request fails.

## Setup & How to Run

1. **Get a free Gemini API key (optional)**:
   - Visit [Google AI Studio](https://aistudio.google.com/) and create a free API key.
   - Copy `.env.example` to `.env` and paste your key:
     ```bash
     copy .env.example .env
     ```
   - Edit `.env` and set `GEMINI_API_KEY=...` (leave `GEMINI_MODEL=` blank to use the default `gemini-2.5-flash-lite`, or specify another Gemini model).
   - *Note: If you skip this step or leave the key blank, the chatbot automatically runs in **Basic mode** using local keyword matching.*

2. **Install dependencies and run**:
   ```bash
   pip install -r requirements.txt
   python app.py
   ```
   Open **http://127.0.0.1:5000** in your browser.

## Run Tests
```bash
python tests/test_app.py
```
Tests use a temporary SQLite database and run without calling the live Gemini API.
