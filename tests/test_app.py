import app


def test_health_check():
    data = app.health_check()
    assert data["status"] == "ok"
    assert "SDG 3" in data["sdg"]


def test_dashboard_loads():
    data = app.get_dashboard()
    assert "medications" in data
    assert "vitals" in data
    assert "risk" in data
    assert len(data["medications"]) >= 1


def test_medication_crud():
    created = app.create_medication(
        app.MedicationCreate(
            name="Losartan",
            dosage="50 mg",
            schedule_time="09:00 AM",
            category="Cardiovascular",
            instructions="Take daily",
        )
    )
    med_id = created["medication"]["id"]

    updated = app.patch_medication(med_id, app.MedicationStatusUpdate(status="taken"))
    assert updated["medication"]["status"] == "taken"

    deleted = app.remove_medication(med_id)
    assert deleted["deleted"] is True


def test_risk_predictor_low_and_high():
    low = app.predict_risk(
        app.RiskPredictRequest(
            age=32,
            systolic_bp=115,
            diastolic_bp=75,
            fasting_glucose=88,
            resting_hr=68,
            sleep_hours=8.0,
            adherence_rate=98,
            missed_doses_7d=0,
        )
    )
    assert low["risk_level"] == "Low Risk"

    high = app.predict_risk(
        app.RiskPredictRequest(
            age=68,
            systolic_bp=162,
            diastolic_bp=98,
            fasting_glucose=165,
            resting_hr=98,
            sleep_hours=4.5,
            adherence_rate=52,
            missed_doses_7d=6,
        )
    )
    assert high["risk_level"] == "High Risk"
    assert len(high["drivers"]) >= 3


def test_nlp_assistant_chat():
    chat_data = app.chat_with_assistant(
        app.ChatRequest(query="What should I do if I miss a dose?")
    )
    assert "answer" in chat_data
    assert chat_data["category"] == "Medication Adherence"
    assert chat_data["confidence"] > 0.5


if __name__ == "__main__":
    test_health_check()
    test_dashboard_loads()
    test_medication_crud()
    test_risk_predictor_low_and_high()
    test_nlp_assistant_chat()
    print("ALL_5_TESTS_PASSED")
