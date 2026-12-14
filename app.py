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
    """Simple rule-based health risk checker."""
    tips = []
    score = 0

    if systolic_bp >= 140 or diastolic_bp >= 90:
        score += 2
        tips.append("Blood pressure is high. Reduce salt and consult a doctor.")
    elif systolic_bp >= 130:
        score += 1
        tips.append("Blood pressure is slightly elevated. Try a 20-minute daily walk.")

    if blood_sugar >= 126:
        score += 2
        tips.append("Fasting blood sugar is high. Limit sugary drinks and refined carbs.")
    elif blood_sugar >= 100:
        score += 1
        tips.append("Blood sugar is slightly above normal. Eat more fiber and vegetables.")

    if sleep_hours < 6:
        score += 1
        tips.append("You are getting less than 6 hours of sleep. Aim for 7 to 8 hours.")

    if adherence_pct < 75:
        score += 2
        tips.append("You missed several medicines. Set daily mealtime reminders.")

    if score >= 4:
        level = "High Risk"
    elif score >= 2:
        level = "Moderate Risk"
    else:
        level = "Low Risk"

    if not tips:
        tips.append("Great job! Your vitals and medicine habits look healthy.")

    return {"level": level, "tips": tips}


def get_ai_reply(question):
    """Simple keyword-based AI health assistant."""
    q = question.lower().strip()

    if "miss" in q or "forgot" in q or "skip" in q:
        return (
            "If you miss a dose, take it as soon as you remember. "
            "If it is almost time for your next dose, skip the missed one and continue normally. "
            "Never take a double dose."
        )
    if "pressure" in q or "bp" in q or "hypertension" in q:
        return (
            "Normal blood pressure is below 120/80 mmHg. "
            "To keep it healthy, eat less salt, exercise for 30 minutes a day, "
            "and take your blood pressure medicine on time."
        )
    if "sugar" in q or "glucose" in q or "diabetes" in q:
        return (
            "A normal fasting blood sugar level is between 70 and 99 mg/dL. "
            "Drink plenty of water, eat balanced meals with fiber, and walk for 15 minutes after eating."
        )
    if "sleep" in q or "tired" in q or "stress" in q:
        return (
            "Adults need 7 to 9 hours of sleep each night. "
            "Good sleep helps control blood pressure, blood sugar, and daily energy."
        )
    if "emergency" in q or "chest" in q or "pain" in q or "dizzy" in q:
        return (
            "If you feel chest pain, trouble breathing, or severe dizziness, "
            "please call emergency services or visit the nearest hospital immediately."
        )
    return (
        "I can help with questions about missed medicines, blood pressure, blood sugar, "
        "sleep, and healthy daily habits. Always consult a doctor for medical advice."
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
