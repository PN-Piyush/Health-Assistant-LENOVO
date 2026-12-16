import os
import sqlite3
import tempfile
from pathlib import Path

from app import app


def run_tests():
    old_key = os.environ.pop("GEMINI_API_KEY", None)

    with tempfile.TemporaryDirectory() as tmpdir:
        app.config["DB_PATH"] = str(Path(tmpdir) / "test_health.db")
        client = app.test_client()

        r = client.get("/api/data")
        assert r.status_code == 200
        data = r.get_json()
        assert len(data["medications"]) == 4
        assert "risk" in data

        h_resp = client.get("/api/history")
        assert h_resp.status_code == 200
        hist = h_resp.get_json()
        assert len(hist["vitals_history"]) == 14
        assert len(hist["adherence_history"]) == 14

        r = client.post("/api/medications", json={"name": "Aspirin", "dose": "75 mg", "time": "08:00 AM"})
        assert r.status_code == 200
        assert "aspirin" in r.get_json()["message"].lower()

        r = client.post("/api/health-check", json={
            "systolic_bp": 145, "diastolic_bp": 92, "blood_sugar": 130, "sleep_hours": 5.5
        })
        assert r.status_code == 200

        h_resp2 = client.get("/api/history")
        assert h_resp2.status_code == 200
        latest_v = h_resp2.get_json()["vitals_history"][-1]
        assert latest_v["systolic_bp"] == 145
        assert latest_v["blood_sugar"] == 130

        conn = sqlite3.connect(app.config["DB_PATH"])
        try:
            total_rows = conn.execute("SELECT COUNT(*) FROM vitals_history").fetchone()[0]
            assert total_rows == 15
        finally:
            conn.close()

        c_resp = client.post("/api/chat", json={"question": "What if I miss a dose?"})
        assert c_resp.status_code == 200
        c_data = c_resp.get_json()
        assert c_data["source"] == "fallback"
        assert "doctor" in c_data["reply"].lower()

        e_resp = client.post("/api/chat", json={"question": "I have chest pain and trouble breathing"})
        assert e_resp.status_code == 200
        e_data = e_resp.get_json()
        assert e_data["source"] == "fallback"
        assert "emergency" in e_data["reply"].lower()

    if old_key is not None:
        os.environ["GEMINI_API_KEY"] = old_key

    print("ALL_UPGRADED_TESTS_PASSED")


if __name__ == "__main__":
    run_tests()
