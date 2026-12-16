import json
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from google import genai
from google.genai import types

load_dotenv()

app = Flask(__name__, static_folder="static")
DEFAULT_DB = Path(__file__).parent / "health.db"
app.config["DB_PATH"] = str(DEFAULT_DB)

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash-lite"

EMERGENCY_KEYWORDS = [
    "chest pain",
    "trouble breathing",
    "difficulty breathing",
    "shortness of breath",
    "severe dizziness",
    "sudden weakness",
    "stroke",
    "fainting",
    "unconscious",
    "confusion",
    "slurred speech",
    "facial drooping",
    "emergency",
]

EMERGENCY_REPLY = (
    "If you or someone nearby has chest pain, trouble breathing, severe dizziness, "
    "sudden weakness, stroke symptoms, or confusion with very high/low blood sugar, "
    "contact local emergency services or go to the nearest hospital immediately."
)

SYSTEM_INSTRUCTION = (
    "You are a general health-information assistant for a medicine and vitals tracker. "
    "You must NOT diagnose, prescribe, or change doses. "
    "Always recommend consulting a doctor or pharmacist for personal medical decisions. "
    "For emergency signs (chest pain, trouble breathing, severe dizziness, sudden weakness, "
    "stroke symptoms, very high or low blood sugar with confusion), tell the user to contact "
    "emergency services immediately. "
    "Keep answers under 120 words, in simple, clear language. "
    "If the user asks about non-health topics, politely refuse and guide them back to health questions."
)


def get_db():
    conn = sqlite3.connect(app.config["DB_PATH"])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dose TEXT NOT NULL,
            time TEXT NOT NULL,
            taken INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vitals_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            systolic_bp INTEGER NOT NULL,
            diastolic_bp INTEGER NOT NULL,
            blood_sugar INTEGER NOT NULL,
            sleep_hours REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS adherence_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            taken_count INTEGER NOT NULL,
            total_count INTEGER NOT NULL,
            adherence_pct INTEGER NOT NULL
        )
    """)

    med_count = cur.execute("SELECT COUNT(*) FROM medications").fetchone()[0]
    legacy_json = Path(__file__).parent / "data.json"
    legacy_data = None
    if legacy_json.exists():
        try:
            legacy_data = json.loads(legacy_json.read_text(encoding="utf-8"))
        except Exception:
            legacy_data = None

    if med_count == 0:
        if legacy_data and legacy_data.get("medications"):
            meds_to_seed = [
                (m["name"], m["dose"], m["time"], 1 if m.get("taken") else 0)
                for m in legacy_data["medications"]
            ]
        else:
            meds_to_seed = [
                ("Metformin", "500 mg", "08:00 AM", 1),
                ("Amlodipine", "5 mg", "09:00 AM", 1),
                ("Atorvastatin", "20 mg", "09:00 PM", 0),
                ("Vitamin D", "1000 IU", "01:00 PM", 0),
            ]
        cur.executemany(
            "INSERT INTO medications (name, dose, time, taken) VALUES (?, ?, ?, ?)",
            meds_to_seed,
        )

    vitals_count = cur.execute("SELECT COUNT(*) FROM vitals_history").fetchone()[0]
    today = datetime.now().date()
    if vitals_count == 0:
        sample_vitals = [
            (132, 85, 116, 6.5),
            (130, 84, 114, 6.8),
            (129, 83, 111, 7.0),
            (131, 84, 113, 6.5),
            (128, 82, 109, 7.2),
            (127, 82, 108, 7.0),
            (126, 81, 106, 7.4),
            (128, 82, 107, 6.9),
            (125, 81, 104, 7.5),
            (126, 80, 105, 7.3),
            (124, 80, 103, 7.6),
            (125, 81, 104, 7.2),
            (123, 79, 101, 7.8),
        ]
        for idx, (sbp, dbp, sugar, slp) in enumerate(sample_vitals):
            day_str = (today - timedelta(days=13 - idx)).strftime("%Y-%m-%d")
            cur.execute(
                "INSERT INTO vitals_history (recorded_at, systolic_bp, diastolic_bp, blood_sugar, sleep_hours) VALUES (?, ?, ?, ?, ?)",
                (day_str, sbp, dbp, sugar, slp),
            )

        h = (legacy_data or {}).get("health", {})
        cur.execute(
            "INSERT INTO vitals_history (recorded_at, systolic_bp, diastolic_bp, blood_sugar, sleep_hours) VALUES (?, ?, ?, ?, ?)",
            (
                today.strftime("%Y-%m-%d"),
                int(h.get("systolic_bp", 124)),
                int(h.get("diastolic_bp", 80)),
                int(h.get("blood_sugar", 102)),
                float(h.get("sleep_hours", 7.5)),
            ),
        )

    adh_count = cur.execute("SELECT COUNT(*) FROM adherence_history").fetchone()[0]
    if adh_count == 0:
        sample_taken = [2, 3, 2, 3, 3, 4, 3, 3, 4, 3, 4, 3, 4]
        for idx, taken_val in enumerate(sample_taken):
            day_str = (today - timedelta(days=13 - idx)).strftime("%Y-%m-%d")
            pct = round((taken_val / 4) * 100)
            cur.execute(
                "INSERT INTO adherence_history (recorded_at, taken_count, total_count, adherence_pct) VALUES (?, ?, ?, ?)",
                (day_str, taken_val, 4, pct),
            )

        rows = cur.execute("SELECT taken FROM medications").fetchall()
        t_cnt = sum(1 for r in rows if r["taken"])
        tot_cnt = len(rows)
        pct = round((t_cnt / tot_cnt) * 100) if tot_cnt else 100
        cur.execute(
            "INSERT INTO adherence_history (recorded_at, taken_count, total_count, adherence_pct) VALUES (?, ?, ?, ?)",
            (today.strftime("%Y-%m-%d"), t_cnt, tot_cnt, pct),
        )

    conn.commit()
    conn.close()


def record_today_adherence(conn):
    rows = conn.execute("SELECT taken FROM medications").fetchall()
    taken_count = sum(1 for r in rows if r["taken"])
    total_count = len(rows)
    adherence_pct = round((taken_count / total_count) * 100) if total_count else 100
    today_str = datetime.now().strftime("%Y-%m-%d")

    existing = conn.execute(
        "SELECT id FROM adherence_history WHERE recorded_at = ?", (today_str,)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE adherence_history SET taken_count = ?, total_count = ?, adherence_pct = ? WHERE id = ?",
            (taken_count, total_count, adherence_pct, existing["id"]),
        )
    else:
        conn.execute(
            "INSERT INTO adherence_history (recorded_at, taken_count, total_count, adherence_pct) VALUES (?, ?, ?, ?)",
            (today_str, taken_count, total_count, adherence_pct),
        )


def fetch_current_state():
    init_db()
    conn = get_db()
    med_rows = conn.execute("SELECT id, name, dose, time, taken FROM medications ORDER BY id ASC").fetchall()
    medications = [
        {"id": r["id"], "name": r["name"], "dose": r["dose"], "time": r["time"], "taken": bool(r["taken"])}
        for r in med_rows
    ]
    latest_v = conn.execute(
        "SELECT systolic_bp, diastolic_bp, blood_sugar, sleep_hours FROM vitals_history ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()

    health = {
        "systolic_bp": latest_v["systolic_bp"] if latest_v else 124,
        "diastolic_bp": latest_v["diastolic_bp"] if latest_v else 80,
        "blood_sugar": latest_v["blood_sugar"] if latest_v else 102,
        "sleep_hours": latest_v["sleep_hours"] if latest_v else 7.5,
    }
    return medications, health


MEDICINE_INFO = {
    "metformin": "commonly prescribed to support blood glucose regulation",
    "amlodipine": "commonly prescribed to help manage blood pressure",
    "losartan": "commonly prescribed for blood pressure and cardiovascular support",
    "atorvastatin": "commonly prescribed to help manage cholesterol and lipid levels",
    "insulin": "used to regulate blood glucose levels; timing is clinically important",
    "aspirin": "commonly used for cardiovascular or antiplatelet support",
    "vitamin d": "commonly used to support bone health and vitamin D levels",
    "paracetamol": "commonly used for temporary relief of fever or mild pain",
}


def get_medicine_note(name):
    lower = name.lower()
    for key, desc in MEDICINE_INFO.items():
        if key in lower:
            return desc
    return "part of your recorded regimen; follow your physician's specific instructions"


def check_health_risk(systolic_bp, diastolic_bp, blood_sugar, sleep_hours, adherence_pct, medications):
    tips = []
    score = 0

    if systolic_bp >= 140 or diastolic_bp >= 90:
        score += 2
        tips.append("Blood pressure exceeds 140/90 mmHg (hypertensive threshold). Please schedule a clinical evaluation with your physician.")
    elif systolic_bp >= 130:
        score += 1
        tips.append("Blood pressure is mildly elevated above 120/80 mmHg. Consider monitoring trends and reviewing them with your physician.")

    if blood_sugar >= 126:
        score += 2
        tips.append("Fasting blood glucose is 126 mg/dL or higher (hyperglycemic threshold). Consult your physician for diagnostic confirmation.")
    elif blood_sugar >= 100:
        score += 1
        tips.append("Fasting blood glucose is mildly elevated (100–125 mg/dL). Ongoing monitoring and physician consultation are advised.")

    if sleep_hours < 6:
        score += 1
        tips.append("Sleep duration is below 6 hours. Persistent sleep insufficiency should be discussed during a clinical consultation.")

    pending_meds = [m for m in medications if not m["taken"]]
    taken_meds = [m for m in medications if m["taken"]]

    if pending_meds:
        if adherence_pct < 75:
            score += 2
        for m in pending_meds[:2]:
            note = get_medicine_note(m["name"])
            tips.append(f"{m['name']} ({m['dose']}) is currently Pending — {note}. Discuss any missed doses with your physician.")
    elif taken_meds:
        names = ", ".join(m["name"] for m in taken_meds[:3])
        tips.append(f"All scheduled doses ({names}) are marked Taken. Continue monitoring your clinical response with your physician.")

    if score >= 4:
        level = "Clinical Evaluation Recommended"
    elif score >= 2:
        level = "Borderline Clinical Findings"
    else:
        level = "Within Reference Limits"

    if not tips:
        tips.append("Recorded parameters fall within standard reference intervals; however, a comprehensive clinical examination is required to confirm overall health status.")

    tips.append("Disclaimer: These automated observations are informational only and do not constitute a medical diagnosis or guarantee of clinical outcomes.")

    return {"level": level, "tips": tips}


def is_emergency(question):
    q = question.lower()
    return any(kw in q for kw in EMERGENCY_KEYWORDS)


def get_ai_reply(question):
    q = question.lower().strip()

    if is_emergency(q):
        return EMERGENCY_REPLY
    if "miss" in q or "forgot" in q or "skip" in q:
        return (
            "General guidance for a missed dose is often to take it when remembered unless the next dose is soon, "
            "and to avoid doubling doses—however, rules vary by medicine. Please check your prescription label or ask your doctor or pharmacist."
        )
    if "pressure" in q or "bp" in q or "hypertension" in q:
        return (
            "A typical reference blood pressure is below 120/80 mmHg, though individual targets vary by person. "
            "Lifestyle habits may support blood pressure, but only your doctor can evaluate your readings or adjust treatment."
        )
    if "sugar" in q or "glucose" in q or "diabetes" in q:
        return (
            "A typical fasting blood sugar reference is 70 to 99 mg/dL, though targets differ for each patient. "
            "Please share your blood sugar log with your doctor for personalized advice."
        )
    if "sleep" in q or "tired" in q or "stress" in q:
        return (
            "Most adults are advised to aim for 7 to 9 hours of sleep per night. "
            "If you experience persistent fatigue or poor sleep, a doctor can help check for underlying causes."
        )
    return (
        "I can share general information about blood pressure, blood sugar, sleep, and missed doses, "
        "but I cannot diagnose conditions or predict outcomes. Please consult a qualified doctor for personal medical advice."
    )


def ask_gemini_with_context(question, medications, adherence, health):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_key_here":
        return None

    model_name = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL
    meds_summary = ", ".join(
        f"{m['name']} ({m['dose']} at {m['time']}): {'Taken' if m['taken'] else 'Pending'}"
        for m in medications
    ) or "No medicines listed"

    prompt = (
        f"User's current tracker context:\n"
        f"- Medicines: {meds_summary}\n"
        f"- Adherence today: {adherence}%\n"
        f"- Latest Blood Pressure: {health['systolic_bp']}/{health['diastolic_bp']} mmHg\n"
        f"- Latest Fasting Blood Sugar: {health['blood_sugar']} mg/dL\n"
        f"- Sleep: {health['sleep_hours']} hours\n\n"
        f"User question: {question}"
    )

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=10000),
        )
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                max_output_tokens=200,
                temperature=0.3,
            ),
        )
        text = (response.text or "").strip()
        return text if text else None
    except Exception:
        return None


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/api/data", methods=["GET"])
def get_all_data():
    meds, h = fetch_current_state()
    taken_count = sum(1 for m in meds if m["taken"])
    adherence = round((taken_count / len(meds)) * 100) if meds else 100
    risk = check_health_risk(
        h["systolic_bp"], h["diastolic_bp"], h["blood_sugar"], h["sleep_hours"], adherence, meds
    )
    return jsonify({
        "medications": meds,
        "taken_count": taken_count,
        "total_count": len(meds),
        "adherence": adherence,
        "health": h,
        "risk": risk,
    })


@app.route("/api/history", methods=["GET"])
def get_history():
    init_db()
    conn = get_db()
    v_rows = conn.execute(
        "SELECT recorded_at, systolic_bp, diastolic_bp, blood_sugar, sleep_hours "
        "FROM vitals_history ORDER BY id DESC LIMIT 14"
    ).fetchall()
    a_rows = conn.execute(
        "SELECT recorded_at, taken_count, total_count, adherence_pct "
        "FROM adherence_history ORDER BY id DESC LIMIT 14"
    ).fetchall()
    conn.close()

    return jsonify({
        "vitals_history": [dict(r) for r in reversed(v_rows)],
        "adherence_history": [dict(r) for r in reversed(a_rows)],
    })


@app.route("/api/medications", methods=["POST"])
def add_medication():
    body = request.get_json()
    init_db()
    conn = get_db()
    conn.execute(
        "INSERT INTO medications (name, dose, time, taken) VALUES (?, ?, ?, 0)",
        (body["name"], body["dose"], body["time"]),
    )
    record_today_adherence(conn)
    conn.commit()
    conn.close()

    note = get_medicine_note(body["name"])
    return jsonify({
        "ok": True,
        "message": f"Added {body['name']} ({body['dose']}), {note}. Confirm dosing with your physician.",
    })


@app.route("/api/medications/<int:med_id>/toggle", methods=["POST"])
def toggle_medication(med_id):
    init_db()
    conn = get_db()
    row = conn.execute(
        "SELECT id, name, dose, taken FROM medications WHERE id = ?", (med_id,)
    ).fetchone()
    msg = "Updated medication status."
    if row:
        new_taken = 0 if row["taken"] else 1
        conn.execute("UPDATE medications SET taken = ? WHERE id = ?", (new_taken, med_id))
        note = get_medicine_note(row["name"])
        state = "Taken" if new_taken else "Pending"
        msg = f"{row['name']} ({row['dose']}) marked {state} — {note}."
        record_today_adherence(conn)
        conn.commit()
    conn.close()
    return jsonify({"ok": True, "message": msg})


@app.route("/api/medications/<int:med_id>", methods=["DELETE"])
def delete_medication(med_id):
    init_db()
    conn = get_db()
    removed = conn.execute(
        "SELECT name, dose FROM medications WHERE id = ?", (med_id,)
    ).fetchone()
    conn.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    record_today_adherence(conn)
    conn.commit()
    conn.close()

    msg = (
        f"Removed {removed['name']} ({removed['dose']}). Consult your physician before discontinuing any prescribed therapy."
        if removed else "Medication removed."
    )
    return jsonify({"ok": True, "message": msg})


@app.route("/api/health-check", methods=["POST"])
def update_health_check():
    body = request.get_json()
    init_db()
    conn = get_db()
    conn.execute(
        "INSERT INTO vitals_history (recorded_at, systolic_bp, diastolic_bp, blood_sugar, sleep_hours) VALUES (?, ?, ?, ?, ?)",
        (
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            int(body["systolic_bp"]),
            int(body["diastolic_bp"]),
            int(body["blood_sugar"]),
            float(body["sleep_hours"]),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@app.route("/api/chat", methods=["POST"])
def chat():
    body = request.get_json() or {}
    question = body.get("question", "").strip()

    if is_emergency(question):
        return jsonify({"reply": EMERGENCY_REPLY, "source": "fallback"})

    meds, health = fetch_current_state()
    taken_count = sum(1 for m in meds if m["taken"])
    adherence = round((taken_count / len(meds)) * 100) if meds else 100

    gemini_reply = ask_gemini_with_context(question, meds, adherence, health)
    if gemini_reply:
        return jsonify({"reply": gemini_reply, "source": "gemini"})

    return jsonify({"reply": get_ai_reply(question), "source": "fallback"})


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
