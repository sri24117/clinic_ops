from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from typing import Any

from .config import DB_PATH


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS clinics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                area TEXT NOT NULL,
                consultation_fee INTEGER NOT NULL,
                open_time TEXT NOT NULL,
                close_time TEXT NOT NULL,
                break_start TEXT NOT NULL,
                break_end TEXT NOT NULL,
                languages TEXT NOT NULL,
                bot_status TEXT NOT NULL,
                plan TEXT NOT NULL,
                mrr INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinic_id INTEGER NOT NULL,
                patient_name TEXT NOT NULL,
                patient_phone TEXT NOT NULL,
                scheduled_at TEXT NOT NULL,
                complaint TEXT,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (clinic_id) REFERENCES clinics(id)
            );

            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinic_id INTEGER NOT NULL,
                patient_name TEXT NOT NULL,
                patient_phone TEXT NOT NULL,
                complaint TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (clinic_id) REFERENCES clinics(id)
            );

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinic_id INTEGER NOT NULL,
                patient_name TEXT NOT NULL,
                patient_phone TEXT NOT NULL,
                channel TEXT NOT NULL,
                last_message TEXT NOT NULL,
                bot_reply TEXT NOT NULL,
                intent TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (clinic_id) REFERENCES clinics(id)
            );

            CREATE TABLE IF NOT EXISTS clinic_faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinic_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (clinic_id) REFERENCES clinics(id)
            );

            CREATE TABLE IF NOT EXISTS owner_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinic_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (clinic_id) REFERENCES clinics(id)
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        ensure_columns(conn)

        count = conn.execute("SELECT COUNT(*) AS total FROM clinics").fetchone()["total"]
        if count:
            seed_faqs(conn)
            return

        clinics = [
            ("Ameerpet Family Clinic", "Dr. Anil Rao", "Dr. Anil Rao", "+919100001001", "Ameerpet", 400, "10:00", "20:00", "13:00", "16:00", "English, Telugu", "active", "Founding", 2999),
            ("KPHB General Care", "Dr. Meera Reddy", "Dr. Meera Reddy", "+919100001002", "KPHB", 350, "09:30", "19:30", "13:30", "16:30", "English, Telugu", "active", "Founding", 2999),
            ("LB Nagar Health Point", "Dr. Sandeep", "Dr. Sandeep", "+919100001003", "LB Nagar", 300, "10:00", "21:00", "14:00", "17:00", "English, Telugu", "watch", "Trial", 0),
        ]
        conn.executemany(
            """
            INSERT INTO clinics (
                name, owner_name, doctor_name, phone, area, consultation_fee,
                open_time, close_time, break_start, break_end, languages,
                bot_status, plan, mrr
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            clinics,
        )

        tomorrow = date.today() + timedelta(days=1)
        appts = [
            (1, "Ravi Kumar", "+919800001111", f"{tomorrow}T10:30:00", "Fever and body pains", "confirmed", "mock_whatsapp"),
            (1, "Lakshmi", "+919800001112", f"{tomorrow}T11:00:00", "Headache", "booked", "mock_whatsapp"),
            (2, "Suresh", "+919800001113", f"{tomorrow}T17:30:00", "Child cough", "confirmed", "dashboard"),
        ]
        conn.executemany(
            """
            INSERT INTO appointments (
                clinic_id, patient_name, patient_phone, scheduled_at, complaint,
                status, source, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [(*appt, now_iso()) for appt in appts],
        )
        seed_faqs(conn)


def ensure_columns(conn: sqlite3.Connection) -> None:
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(clinics)").fetchall()}
    additions = {
        "address": "TEXT NOT NULL DEFAULT ''",
        "closed_days": "TEXT NOT NULL DEFAULT 'Sunday'",
        "slot_duration": "INTEGER NOT NULL DEFAULT 15",
        "setup_fee": "INTEGER NOT NULL DEFAULT 4999",
    }
    for column, definition in additions.items():
        if column not in columns:
            conn.execute(f"ALTER TABLE clinics ADD COLUMN {column} {definition}")


def seed_faqs(conn: sqlite3.Connection) -> None:
    faqs = []
    clinic_rows = conn.execute("SELECT id FROM clinics ORDER BY id").fetchall()
    for row in clinic_rows:
        clinic_id = row["id"]
        count = conn.execute(
            "SELECT COUNT(*) AS total FROM clinic_faqs WHERE clinic_id = ?",
            (clinic_id,),
        ).fetchone()["total"]
        if count:
            continue
        faqs.extend(
            [
                (clinic_id, "What is the consultation fee?", "Consultation fee is stored clinic-wise and shown before appointment booking.", "Fees", now_iso()),
                (clinic_id, "Can I book appointment tomorrow?", "Yes. The bot checks manual slots and books the next available appointment.", "Appointments", now_iso()),
                (clinic_id, "Doctor eppudu available?", "Doctor availability follows the clinic timings and break schedule.", "Telugu", now_iso()),
            ]
        )
    if faqs:
        conn.executemany(
            "INSERT INTO clinic_faqs (clinic_id, question, answer, category, created_at) VALUES (?, ?, ?, ?, ?)",
            faqs,
        )
