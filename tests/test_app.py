from app import app


def run_tests():
    client = app.test_client()

    r = client.get("/api/data")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data["medications"]) >= 1
    assert "risk" in data

    r = client.post("/api/medications", json={"name": "Aspirin", "dose": "75 mg", "time": "08:00 AM"})
    assert r.status_code == 200

    r = client.post("/api/health-check", json={
        "systolic_bp": 145, "diastolic_bp": 92, "blood_sugar": 130, "sleep_hours": 5.5
    })
    assert r.status_code == 200

    r = client.post("/api/chat", json={"question": "What if I miss a dose?"})
    assert r.status_code == 200
    assert "never take a double dose" in r.get_json()["reply"].lower()

    print("ALL_BEGINNER_TESTS_PASSED")


if __name__ == "__main__":
    run_tests()
