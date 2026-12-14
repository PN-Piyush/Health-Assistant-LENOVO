"""
SQLite persistence layer for MedPulse AI (medications, dose logs, vitals, and chat history).
Seeds realistic demo data on first run so the dashboard is immediately demonstrable.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List


DB_PATH = Path(__file__).parent / "medpulse.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dosage TEXT NOT NULL,
            schedule_time TEXT NOT NULL,
            category TEXT NOT NULL,
            instructions TEXT DEFAULT '',
            status TEXT DEFAULT 'pending',
            streak_days INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            systolic_bp INTEGER NOT NULL,
            diastolic_bp INTEGER NOT NULL,
            fasting_glucose INTEGER NOT NULL,
            resting_hr INTEGER NOT NULL,
            sleep_hours REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS dose_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            med_id INTEGER NOT NULL,
            med_name TEXT NOT NULL,
            action TEXT NOT NULL,
            logged_at TEXT NOT NULL
        )
    """)

    # Seed realistic demo data if empty
    med_count = cur.execute("SELECT COUNT(*) FROM medications").fetchone()[0]
    if med_count == 0:
        seed_meds = [
            ("Metformin XR", "500 mg", "08:00 AM", "Metabolic", "Take with breakfast", "taken", 12),
            ("Amlodipine", "5 mg", "08:30 AM", "Cardiovascular", "Take once daily", "taken", 14),
            ("Atorvastatin", "20 mg", "09:00 PM", "Cholesterol", "Take at bedtime", "pending", 9),
            ("Vitamin D3", "1000 IU", "01:00 PM", "Supplement", "Take after lunch", "pending", 7),
        ]
        cur.executemany(
            "INSERT INTO medications (name, dosage, schedule_time, category, instructions, status, streak_days) VALUES (?, ?, ?, ?, ?, ?, ?)",
            seed_meds,
        )

    vitals_count = cur.execute("SELECT COUNT(*) FROM vitals").fetchone()[0]
    if vitals_count == 0:
        now = datetime.now()
        seed_vitals = [
            ((now - timedelta(days=6)).strftime("%Y-%m-%d"), 134, 86, 118, 78, 6.2),
            ((now - timedelta(days=5)).strftime("%Y-%m-%d"), 132, 85, 114, 76, 6.5),
            ((now - timedelta(days=4)).strftime("%Y-%m-%d"), 129, 83, 110, 75, 7.0),
            ((now - timedelta(days=3)).strftime("%Y-%m-%d"), 131, 84, 112, 74, 6.8),
            ((now - timedelta(days=2)).strftime("%Y-%m-%d"), 126, 81, 106, 72, 7.3),
            ((now - timedelta(days=1)).strftime("%Y-%m-%d"), 124, 80, 102, 71, 7.5),
            (now.strftime("%Y-%m-%d"), 122, 79, 99, 70, 7.6),
        ]
        cur.executemany(
            "INSERT INTO vitals (recorded_at, systolic_bp, diastolic_bp, fasting_glucose, resting_hr, sleep_hours) VALUES (?, ?, ?, ?, ?, ?)",
            seed_vitals,
        )

    conn.commit()
    conn.close()


def list_medications(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM medications ORDER BY id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_medication(data: Dict[str, Any], db_path: Path = DB_PATH) -> Dict[str, Any]:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO medications (name, dosage, schedule_time, category, instructions, status, streak_days) VALUES (?, ?, ?, ?, ?, 'pending', 0)",
        (
            data["name"],
            data["dosage"],
            data["schedule_time"],
            data.get("category", "General"),
            data.get("instructions", ""),
        ),
    )
    med_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM medications WHERE id = ?", (med_id,)).fetchone()
    conn.close()
    return dict(row)


def update_medication_status(med_id: int, status: str, db_path: Path = DB_PATH) -> Dict[str, Any] | None:
    conn = get_connection(db_path)
    cur = conn.cursor()
    row = conn.execute("SELECT * FROM medications WHERE id = ?", (med_id,)).fetchone()
    if not row:
        conn.close()
        return None

    streak = row["streak_days"]
    if status == "taken" and row["status"] != "taken":
        streak += 1
    elif status == "missed":
        streak = 0

    cur.execute("UPDATE medications SET status = ?, streak_days = ? WHERE id = ?", (status, streak, med_id))
    cur.execute(
        "INSERT INTO dose_logs (med_id, med_name, action, logged_at) VALUES (?, ?, ?, ?)",
        (med_id, row["name"], status, datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM medications WHERE id = ?", (med_id,)).fetchone()
    conn.close()
    return dict(updated)


def delete_medication(med_id: int, db_path: Path = DB_PATH) -> bool:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def list_vitals(db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM vitals ORDER BY id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_vital(data: Dict[str, Any], db_path: Path = DB_PATH) -> Dict[str, Any]:
    conn = get_connection(db_path)
    cur = conn.cursor()
    recorded_at = data.get("recorded_at") or datetime.now().strftime("%Y-%m-%d")
    cur.execute(
        "INSERT INTO vitals (recorded_at, systolic_bp, diastolic_bp, fasting_glucose, resting_hr, sleep_hours) VALUES (?, ?, ?, ?, ?, ?)",
        (
            recorded_at,
            int(data["systolic_bp"]),
            int(data["diastolic_bp"]),
            int(data["fasting_glucose"]),
            int(data["resting_hr"]),
            float(data["sleep_hours"]),
        ),
    )
    vid = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM vitals WHERE id = ?", (vid,)).fetchone()
    conn.close()
    return dict(row)
