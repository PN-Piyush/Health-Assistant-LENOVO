"""
MedPulse AI — FastAPI Backend
SDG 3: Good Health and Well-Being Capstone Project
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database
from knowledge_base import RESOURCES
from ml_engine import HealthAssistantNLP, HealthRiskPredictor

app = FastAPI(
    title="MedPulse AI — SDG 3 Health Assistant",
    description="AI-powered medication adherence, vitals risk prediction, and preventive health guidance.",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)

database.init_db()
risk_predictor = HealthRiskPredictor()
assistant_nlp = HealthAssistantNLP()


class MedicationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    dosage: str = Field(..., min_length=1, max_length=40)
    schedule_time: str = Field(..., min_length=1, max_length=30)
    category: str = Field(default="General", max_length=40)
    instructions: str = Field(default="", max_length=160)


class MedicationStatusUpdate(BaseModel):
    status: Literal["taken", "pending", "missed"]


class VitalCreate(BaseModel):
    systolic_bp: int = Field(..., ge=60, le=260)
    diastolic_bp: int = Field(..., ge=40, le=160)
    fasting_glucose: int = Field(..., ge=40, le=500)
    resting_hr: int = Field(..., ge=35, le=220)
    sleep_hours: float = Field(..., ge=1.0, le=16.0)
    recorded_at: Optional[str] = None


class RiskPredictRequest(BaseModel):
    age: int = Field(default=48, ge=1, le=120)
    systolic_bp: float = Field(..., ge=60, le=260)
    diastolic_bp: float = Field(..., ge=40, le=160)
    fasting_glucose: float = Field(..., ge=40, le=500)
    resting_hr: float = Field(..., ge=35, le=220)
    sleep_hours: float = Field(..., ge=1.0, le=16.0)
    adherence_rate: float = Field(..., ge=0, le=100)
    missed_doses_7d: int = Field(default=1, ge=0, le=30)


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "MedPulse AI", "sdg": "SDG 3: Good Health and Well-Being"}


@app.get("/api/dashboard")
def get_dashboard():
    meds = database.list_medications()
    vitals = database.list_vitals()
    taken = sum(1 for m in meds if m["status"] == "taken")
    total = len(meds)
    adherence_rate = round((taken / total) * 100, 1) if total > 0 else 100.0

    latest_vital = vitals[-1] if vitals else {
        "systolic_bp": 122,
        "diastolic_bp": 79,
        "fasting_glucose": 99,
        "resting_hr": 70,
        "sleep_hours": 7.5,
    }
    missed_count = sum(1 for m in meds if m["status"] == "missed")

    risk_summary = risk_predictor.predict({
        "age": 48,
        "systolic_bp": latest_vital["systolic_bp"],
        "diastolic_bp": latest_vital["diastolic_bp"],
        "fasting_glucose": latest_vital["fasting_glucose"],
        "resting_hr": latest_vital["resting_hr"],
        "sleep_hours": latest_vital["sleep_hours"],
        "adherence_rate": max(adherence_rate, 75.0) if taken > 0 else 65.0,
        "missed_doses_7d": missed_count,
    })

    return {
        "medications": meds,
        "vitals": vitals,
        "summary": {
            "total_meds": total,
            "taken_today": taken,
            "adherence_rate": adherence_rate,
            "max_streak": max((m["streak_days"] for m in meds), default=0),
            "latest_vital": latest_vital,
        },
        "risk": risk_summary,
        "resources": RESOURCES,
    }


@app.get("/api/medications")
def get_medications():
    return {"medications": database.list_medications()}


@app.post("/api/medications", status_code=201)
def create_medication(payload: MedicationCreate):
    med = database.add_medication(payload.model_dump())
    return {"medication": med}


@app.patch("/api/medications/{med_id}")
def patch_medication(med_id: int, payload: MedicationStatusUpdate):
    updated = database.update_medication_status(med_id, payload.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Medication not found")
    return {"medication": updated}


@app.delete("/api/medications/{med_id}")
def remove_medication(med_id: int):
    if not database.delete_medication(med_id):
        raise HTTPException(status_code=404, detail="Medication not found")
    return {"deleted": True}


@app.get("/api/vitals")
def get_vitals():
    return {"vitals": database.list_vitals()}


@app.post("/api/vitals", status_code=201)
def create_vital(payload: VitalCreate):
    vital = database.add_vital(payload.model_dump())
    return {"vital": vital}


@app.post("/api/predict-risk")
def predict_risk(payload: RiskPredictRequest):
    return risk_predictor.predict(payload.model_dump())


@app.post("/api/chat")
def chat_with_assistant(payload: ChatRequest):
    meds = database.list_medications()
    vitals = database.list_vitals()
    taken = sum(1 for m in meds if m["status"] == "taken")
    adherence = (taken / len(meds) * 100) if meds else 100.0
    context = {
        "adherence_rate": adherence,
        "latest_systolic": vitals[-1]["systolic_bp"] if vitals else None,
    }
    return assistant_nlp.reply(payload.query, context=context)


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    return FileResponse(str(STATIC_DIR / "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
