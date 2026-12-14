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


def check_health_risk(systolic_bp, diastolic_bp, blood_sugar, sleep_hours, adherence_pct):
    """Simple cautious summary of logged vitals and adherence (not a medical diagnosis)."""
    tips = []
    score = 0

    if systolic_bp >= 140 or diastolic_bp >= 90:
        score += 2
        tips.append("Logged blood pressure is above 140/90 mmHg. Please consult a doctor for a proper evaluation.")
    elif systolic_bp >= 130:
        score += 1
        tips.append("Logged blood pressure is slightly above 120/80 mmHg. Consider sharing these readings with your doctor.")

    if blood_sugar >= 126:
        score += 2
        tips.append("Logged fasting blood sugar is 126 mg/dL or higher. Discuss this reading with a healthcare professional.")
    elif blood_sugar >= 100:
        score += 1
        tips.append("Logged blood sugar is slightly above 99 mg/dL. Monitor your readings and ask your doctor for guidance.")

    if sleep_hours < 6:
        score += 1
        tips.append("Logged sleep is under 6 hours. Mention ongoing sleep issues to your doctor.")

    if adherence_pct < 75:
        score += 2
        tips.append("Some scheduled doses are unmarked. Follow your prescribed plan and speak with your doctor if you have trouble taking them.")

    if score >= 4:
        level = "Doctor Review Advised"
    elif score >= 2:
        level = "Some Values Elevated"
    else:
        level = "Within Typical Range"

    if not tips:
        tips.append("Logged numbers are within typical reference ranges, though only a doctor can assess your overall health.")

    tips.append("This tool does not diagnose or guarantee health outcomes. Consult a qualified doctor for medical decisions.")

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
        h["systolic_bp"], h["diastolic_bp"], h["blood_sugar"], h["sleep_hours"], adherence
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
    return jsonify({"ok": True})


@app.route("/api/medications/<int:med_id>/toggle", methods=["POST"])
def toggle_medication(med_id):
    data = load_data()
    for m in data["medications"]:
        if m["id"] == med_id:
            m["taken"] = not m["taken"]
            break
    save_data(data)
    return jsonify({"ok": True})


@app.route("/api/medications/<int:med_id>", methods=["DELETE"])
def delete_medication(med_id):
    data = load_data()
    data["medications"] = [m for m in data["medications"] if m["id"] != med_id]
    save_data(data)
    return jsonify({"ok": True})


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
