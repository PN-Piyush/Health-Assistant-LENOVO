"""
Simple AI Health Assistant for SDG 3: Good Health and Well-Being.
Beginner-friendly Flask application with medication reminders,
simple health check, and a keyword-based AI health chatbot.
"""

import json
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="static")
DATA_FILE = Path(__file__).parent / "data.json"


def load_data():
    """Load medications and vitals from a simple JSON file."""
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    default_data = {
        "medications": [
            {"id": 1, "name": "Metformin", "dose": "500 mg", "time": "08:00 AM", "taken": True},
            {"id": 2, "name": "Amlodipine", "dose": "5 mg", "time": "09:00 AM", "taken": True},
            {"id": 3, "name": "Atorvastatin", "dose": "20 mg", "time": "09:00 PM", "taken": False},
            {"id": 4, "name": "Vitamin D", "dose": "1000 IU", "time": "01:00 PM", "taken": False},
        ],
        "health": {
            "systolic_bp": 124,
            "diastolic_bp": 80,
            "blood_sugar": 102,
            "sleep_hours": 7.5,
        },
    }
    save_data(default_data)
    return default_data


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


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
    """Return a cautious clinical description for a known medicine, or a general note."""
    lower = name.lower()
    for key, desc in MEDICINE_INFO.items():
        if key in lower:
            return desc
    return "part of your recorded regimen; follow your physician's specific instructions"


def check_health_risk(systolic_bp, diastolic_bp, blood_sugar, sleep_hours, adherence_pct, medications):
    """Clinical observation summary based on recorded parameters and specific medicines."""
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


def get_ai_reply(question):
    """Simple keyword-based health information assistant (not a medical diagnosis)."""
    q = question.lower().strip()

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
    if "emergency" in q or "chest" in q or "pain" in q or "dizzy" in q:
        return (
            "If you have chest pain, trouble breathing, severe dizziness, or sudden weakness, "
            "do not wait—contact emergency services or go to the nearest hospital right away."
        )
    return (
        "I can share general information about blood pressure, blood sugar, sleep, and missed doses, "
        "but I cannot diagnose conditions or predict outcomes. Please consult a qualified doctor for personal medical advice."
    )


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/api/data", methods=["GET"])
def get_all_data():
    data = load_data()
    meds = data["medications"]
    taken_count = sum(1 for m in meds if m["taken"])
    adherence = round((taken_count / len(meds)) * 100) if meds else 100
    h = data["health"]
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


@app.route("/api/medications", methods=["POST"])
def add_medication():
    body = request.get_json()
    data = load_data()
    new_id = max((m["id"] for m in data["medications"]), default=0) + 1
    data["medications"].append({
        "id": new_id,
        "name": body["name"],
        "dose": body["dose"],
        "time": body["time"],
        "taken": False,
    })
    save_data(data)
    note = get_medicine_note(body["name"])
    return jsonify({
        "ok": True,
        "message": f"Added {body['name']} ({body['dose']}), {note}. Confirm dosing with your physician.",
    })


@app.route("/api/medications/<int:med_id>/toggle", methods=["POST"])
def toggle_medication(med_id):
    data = load_data()
    msg = "Updated medication status."
    for m in data["medications"]:
        if m["id"] == med_id:
            m["taken"] = not m["taken"]
            note = get_medicine_note(m["name"])
            state = "Taken" if m["taken"] else "Pending"
            msg = f"{m['name']} ({m['dose']}) marked {state} — {note}."
            break
    save_data(data)
    return jsonify({"ok": True, "message": msg})


@app.route("/api/medications/<int:med_id>", methods=["DELETE"])
def delete_medication(med_id):
    data = load_data()
    removed = next((m for m in data["medications"] if m["id"] == med_id), None)
    data["medications"] = [m for m in data["medications"] if m["id"] != med_id]
    save_data(data)
    msg = (
        f"Removed {removed['name']} ({removed['dose']}). Consult your physician before discontinuing any prescribed therapy."
        if removed else "Medication removed."
    )
    return jsonify({"ok": True, "message": msg})


@app.route("/api/health-check", methods=["POST"])
def update_health_check():
    body = request.get_json()
    data = load_data()
    data["health"] = {
        "systolic_bp": int(body["systolic_bp"]),
        "diastolic_bp": int(body["diastolic_bp"]),
        "blood_sugar": int(body["blood_sugar"]),
        "sleep_hours": float(body["sleep_hours"]),
    }
    save_data(data)
    return jsonify({"ok": True})


@app.route("/api/chat", methods=["POST"])
def chat():
    body = request.get_json()
    reply = get_ai_reply(body.get("question", ""))
    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
