"""
Machine Learning & NLP Engine for MedPulse AI (SDG 3: Good Health & Well-Being).

Includes:
1. HealthRiskPredictor: RandomForestClassifier trained on clinical adherence & vitals features
   to predict cardiometabolic & adherence risk with explainable drivers.
2. HealthAssistantNLP: TF-IDF cosine-similarity retriever over the curated SDG 3 knowledge base,
   enriched with live patient context and optional OpenAI LLM enhancement.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from knowledge_base import KNOWLEDGE_BASE, RESOURCES


class HealthRiskPredictor:
    """Predicts health & non-adherence risk from patient vitals and medication adherence."""

    FEATURE_NAMES = [
        "age",
        "systolic_bp",
        "diastolic_bp",
        "fasting_glucose",
        "resting_hr",
        "sleep_hours",
        "adherence_rate",
        "missed_doses_7d",
    ]

    def __init__(self, random_state: int = 42) -> None:
        self.random_state = random_state
        self.model = RandomForestClassifier(
            n_estimators=120,
            max_depth=6,
            random_state=self.random_state,
        )
        self._train_synthetic_model()

    def _train_synthetic_model(self) -> None:
        """Train on a deterministic, clinically grounded synthetic dataset (n=1200)."""
        rng = np.random.default_rng(self.random_state)
        n = 1200

        age = rng.integers(22, 82, size=n)
        systolic_bp = rng.normal(128, 18, size=n).clip(90, 200)
        diastolic_bp = rng.normal(82, 11, size=n).clip(55, 125)
        fasting_glucose = rng.normal(105, 28, size=n).clip(65, 280)
        resting_hr = rng.normal(75, 12, size=n).clip(48, 125)
        sleep_hours = rng.normal(6.8, 1.3, size=n).clip(3.5, 10.0)
        missed_doses_7d = rng.poisson(1.6, size=n).clip(0, 14)
        adherence_rate = (100 - missed_doses_7d * 7.5 + rng.normal(0, 4, size=n)).clip(20, 100)

        X = np.column_stack([
            age,
            systolic_bp,
            diastolic_bp,
            fasting_glucose,
            resting_hr,
            sleep_hours,
            adherence_rate,
            missed_doses_7d,
        ])

        # Clinical risk score formula for labels:
        # 0 = Low Risk, 1 = Moderate Risk, 2 = High Risk
        risk_points = (
            (systolic_bp >= 140).astype(int) * 2
            + ((systolic_bp >= 130) & (systolic_bp < 140)).astype(int) * 1
            + (diastolic_bp >= 90).astype(int) * 1
            + (fasting_glucose >= 126).astype(int) * 2
            + ((fasting_glucose >= 100) & (fasting_glucose < 126)).astype(int) * 1
            + (adherence_rate < 70).astype(int) * 2
            + ((adherence_rate >= 70) & (adherence_rate < 85)).astype(int) * 1
            + (sleep_hours < 5.5).astype(int) * 1
            + (resting_hr > 95).astype(int) * 1
            + (age >= 65).astype(int) * 1
        )

        y = np.where(risk_points >= 5, 2, np.where(risk_points >= 2, 1, 0))
        self.model.fit(X, y)

    def predict(self, payload: Dict[str, float]) -> Dict[str, Any]:
        """Return risk level, class probabilities, explainable drivers, and recommendations."""
        features = np.array([[
            float(payload.get("age", 45)),
            float(payload.get("systolic_bp", 120)),
            float(payload.get("diastolic_bp", 80)),
            float(payload.get("fasting_glucose", 95)),
            float(payload.get("resting_hr", 72)),
            float(payload.get("sleep_hours", 7.0)),
            float(payload.get("adherence_rate", 90)),
            float(payload.get("missed_doses_7d", 1)),
        ]])

        probs = self.model.predict_proba(features)[0]
        pred_class = int(np.argmax(probs))
        labels = {0: "Low Risk", 1: "Moderate Risk", 2: "High Risk"}

        # Weighted overall risk score (0-100)
        risk_score = round(float(probs[1] * 50 + probs[2] * 100), 1)

        drivers = self._explain_drivers(payload)
        actions = self._build_actions(pred_class, payload)

        return {
            "risk_level": labels[pred_class],
            "risk_class": pred_class,
            "risk_score": risk_score,
            "probabilities": {
                "low": round(float(probs[0]) * 100, 1),
                "moderate": round(float(probs[1]) * 100, 1),
                "high": round(float(probs[2]) * 100, 1),
            },
            "drivers": drivers,
            "recommended_actions": actions,
        }

    @staticmethod
    def _explain_drivers(p: Dict[str, float]) -> List[Dict[str, str]]:
        drivers: List[Dict[str, str]] = []
        sbp = float(p.get("systolic_bp", 120))
        dbp = float(p.get("diastolic_bp", 80))
        glu = float(p.get("fasting_glucose", 95))
        adh = float(p.get("adherence_rate", 90))
        slp = float(p.get("sleep_hours", 7.0))
        hr = float(p.get("resting_hr", 72))

        if sbp >= 140 or dbp >= 90:
            drivers.append({"factor": "Elevated Blood Pressure", "detail": f"{int(sbp)}/{int(dbp)} mmHg (Hypertensive range)", "severity": "high"})
        elif sbp >= 130:
            drivers.append({"factor": "Borderline Blood Pressure", "detail": f"{int(sbp)}/{int(dbp)} mmHg (Stage 1 threshold)", "severity": "moderate"})

        if glu >= 126:
            drivers.append({"factor": "High Fasting Glucose", "detail": f"{int(glu)} mg/dL (Above 125 mg/dL threshold)", "severity": "high"})
        elif glu >= 100:
            drivers.append({"factor": "Impaired Fasting Glucose", "detail": f"{int(glu)} mg/dL (Prediabetes range)", "severity": "moderate"})

        if adh < 75:
            drivers.append({"factor": "Low Medication Adherence", "detail": f"{adh:.0f}% adherence increases complication risk", "severity": "high"})
        elif adh < 85:
            drivers.append({"factor": "Inconsistent Dose Timing", "detail": f"{adh:.0f}% adherence (target >= 85%)", "severity": "moderate"})

        if slp < 6.0:
            drivers.append({"factor": "Insufficient Sleep", "detail": f"{slp:.1f} hrs/night (target 7-9 hrs)", "severity": "moderate"})

        if hr > 95:
            drivers.append({"factor": "Elevated Resting Heart Rate", "detail": f"{int(hr)} bpm (normal 60-100 bpm)", "severity": "moderate"})

        if not drivers:
            drivers.append({"factor": "Optimal Baseline Metrics", "detail": "Vitals and medication adherence are within healthy targets", "severity": "low"})

        return drivers

    @staticmethod
    def _build_actions(risk_class: int, p: Dict[str, float]) -> List[str]:
        actions: List[str] = []
        if float(p.get("adherence_rate", 90)) < 85:
            actions.append("Enable 15-minute pre-dose smart reminders and pair pills with daily meals.")
        if float(p.get("systolic_bp", 120)) >= 130:
            actions.append("Log morning and evening blood pressure for 7 days and limit sodium below 2,300 mg/day.")
        if float(p.get("fasting_glucose", 95)) >= 100:
            actions.append("Take a 15-minute walk after meals and prioritize high-fiber, low-glycemic foods.")
        if float(p.get("sleep_hours", 7.0)) < 6.5:
            actions.append("Establish a consistent 7-8 hour sleep window to support blood pressure recovery.")
        if risk_class == 2:
            actions.append("Schedule a preventive follow-up with your primary care clinician within the next 7 days.")
        if not actions:
            actions.append("Maintain your current medication streak and continue weekly vitals check-ins.")
        return actions


class HealthAssistantNLP:
    """TF-IDF NLP health assistant with context-aware responses and optional OpenAI fallback."""

    def __init__(self) -> None:
        self.corpus = [
            f"{item['question']} {item['keywords']} {item['category']} {item['answer']}"
            for item in KNOWLEDGE_BASE
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(self.corpus)

    def reply(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        cleaned = (query or "").strip()
        if not cleaned:
            return {
                "answer": "Please ask a question about your medications, blood pressure, glucose, sleep, or preventive care.",
                "category": "General",
                "confidence": 1.0,
                "recommendation": "Try asking: 'What should I do if I miss a dose?'",
                "resources": RESOURCES[:2],
                "mode": "nlp-local",
            }

        # Optional OpenAI enhancement if user configured OPENAI_API_KEY
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            llm_answer = self._try_openai(cleaned, context, api_key)
            if llm_answer:
                return {
                    "answer": llm_answer,
                    "category": "AI Clinical Guidance",
                    "confidence": 0.95,
                    "recommendation": "Always confirm medication changes with your healthcare provider.",
                    "resources": RESOURCES[:2],
                    "mode": "openai-llm",
                }

        query_vec = self.vectorizer.transform([cleaned])
        sims = cosine_similarity(query_vec, self.matrix)[0]
        best_idx = int(np.argmax(sims))
        best_score = float(sims[best_idx])

        if best_score < 0.06:
            return {
                "answer": (
                    "I can help with medication adherence, missed doses, blood pressure, blood glucose, "
                    "sleep, and SDG 3 preventive care. For specific medical diagnoses or urgent symptoms, "
                    "please consult a licensed healthcare professional."
                ),
                "category": "General Guidance",
                "confidence": round(best_score, 2),
                "recommendation": "Use the Vitals & Risk Predictor tab to evaluate your latest readings.",
                "resources": RESOURCES[:2],
                "mode": "nlp-local",
            }

        item = KNOWLEDGE_BASE[best_idx]
        answer = item["answer"]

        # Personalize with live user context if available
        if context:
            adh = context.get("adherence_rate")
            sbp = context.get("latest_systolic")
            if adh is not None and item["id"] == "missed_dose_general":
                answer += f" (Your current tracked adherence is {adh:.0f}%.)"
            if sbp is not None and item["id"] == "hypertension_bp":
                answer += f" (Your latest logged systolic BP is {int(sbp)} mmHg.)"

        return {
            "answer": answer,
            "category": item["category"],
            "confidence": round(min(0.99, 0.55 + best_score), 2),
            "recommendation": item["recommendation"],
            "resources": [r for r in RESOURCES if r["tag"] in ("SDG 3.4", "UN SDG 3")] + RESOURCES[:1],
            "mode": "nlp-local",
        }

    @staticmethod
    def _try_openai(query: str, context: Optional[Dict[str, Any]], api_key: str) -> Optional[str]:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            ctx_str = f"Patient context: {context}" if context else ""
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are MedPulse AI, an SDG 3 preventive health and medication adherence assistant. "
                            "Give concise, evidence-based, safe guidance in 3-5 sentences and remind users to consult a doctor for medical decisions."
                        ),
                    },
                    {"role": "user", "content": f"{ctx_str}\nQuestion: {query}"},
                ],
                max_tokens=220,
                temperature=0.3,
            )
            return resp.choices[0].message.content
        except Exception:
            return None
