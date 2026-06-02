from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta

from fastapi import HTTPException

from .database import now_iso
from .schemas import MockMessage


def get_clinic(conn: sqlite3.Connection, clinic_id: int) -> sqlite3.Row:
    clinic = conn.execute("SELECT * FROM clinics WHERE id = ?", (clinic_id,)).fetchone()
    if not clinic:
        raise HTTPException(status_code=404, detail="Clinic not found")
    return clinic


def next_available_slot(conn: sqlite3.Connection, clinic: sqlite3.Row) -> str:
    target = date.today() + timedelta(days=1)
    closed_days = [day.strip().lower() for day in clinic["closed_days"].split(",") if day.strip()]
    while target.strftime("%A").lower() in closed_days:
        target += timedelta(days=1)

    start_hour, start_minute = [int(part) for part in clinic["open_time"].split(":")]
    break_start = clinic["break_start"]
    break_end = clinic["break_end"]
    slot_duration = int(clinic["slot_duration"] or 15)

    existing = {
        row["scheduled_at"][:16]
        for row in conn.execute(
            "SELECT scheduled_at FROM appointments WHERE clinic_id = ? AND date(scheduled_at) = ?",
            (clinic["id"], target.isoformat()),
        ).fetchall()
    }

    slot = datetime(target.year, target.month, target.day, start_hour, start_minute)
    for _ in range(32):
        stamp = slot.isoformat(timespec="minutes")
        hhmm = stamp[11:16]
        if break_start <= hhmm < break_end:
            slot += timedelta(minutes=slot_duration)
            continue
        if stamp not in existing:
            return slot.isoformat(timespec="seconds")
        slot += timedelta(minutes=slot_duration)

    return datetime(target.year, target.month, target.day, 18, 0).isoformat(timespec="seconds")


def detect_intent(message: str) -> str:
    text = message.lower()
    booking_words = ["appointment", "book", "slot", "tomorrow", "kavali", "appt", "visit"]
    fee_words = ["fee", "fees", "cost", "charge", "entha"]
    timing_words = ["time", "timing", "open", "available", "eppudu", "doctor"]
    location_words = ["location", "address", "where", "ekkada"]
    cancel_words = ["cancel", "reschedule", "postpone", "raddhu"]
    emergency_words = ["emergency", "chest pain", "breathing", "serious", "urgent"]
    service_words = ["service", "treatment", "fever", "cold", "cough", "skin", "child"]
    if any(word in text for word in emergency_words):
        return "emergency"
    if any(word in text for word in cancel_words):
        return "cancel"
    if any(word in text for word in booking_words):
        return "booking"
    if any(word in text for word in fee_words):
        return "fees"
    if any(word in text for word in timing_words):
        return "timings"
    if any(word in text for word in location_words):
        return "location"
    if any(word in text for word in service_words):
        return "services"
    return "lead"


def find_faq_answer(conn: sqlite3.Connection, clinic_id: int, message: str) -> str | None:
    text = message.lower()
    rows = conn.execute(
        "SELECT question, answer FROM clinic_faqs WHERE clinic_id = ? ORDER BY id",
        (clinic_id,),
    ).fetchall()
    for row in rows:
        terms = [part for part in row["question"].lower().replace("?", "").split() if len(part) > 3]
        if any(term in text for term in terms):
            return row["answer"]
    return None


def create_owner_alert(conn: sqlite3.Connection, clinic_id: int, title: str, message: str) -> int:
    cursor = conn.execute(
        """
        INSERT INTO owner_alerts (clinic_id, title, message, status, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (clinic_id, title, message, "ready", now_iso()),
    )
    return int(cursor.lastrowid)


def create_appointment(
    conn: sqlite3.Connection,
    clinic_id: int,
    patient_name: str,
    patient_phone: str,
    scheduled_at: str,
    complaint: str,
    source: str,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO appointments (
            clinic_id, patient_name, patient_phone, scheduled_at, complaint,
            status, source, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (clinic_id, patient_name, patient_phone, scheduled_at, complaint, "booked", source, now_iso()),
    )
    appointment_id = int(cursor.lastrowid)
    clinic = get_clinic(conn, clinic_id)
    readable = datetime.fromisoformat(scheduled_at).strftime("%d %b, %I:%M %p")
    create_owner_alert(
        conn,
        clinic_id,
        "New appointment booked",
        f"{patient_name} ({patient_phone}) booked {readable} at {clinic['name']}. Complaint: {complaint or 'General consultation'}.",
    )
    return appointment_id


def build_reply(conn: sqlite3.Connection, clinic: sqlite3.Row, payload: MockMessage) -> tuple[str, str, int | None]:
    intent = detect_intent(payload.message)
    appointment_id: int | None = None

    if intent == "fees":
        return (
            f"{clinic['name']} consultation fee is Rs {clinic['consultation_fee']}. "
            f"Doctor is available {clinic['open_time']} to {clinic['close_time']}.",
            intent,
            appointment_id,
        )

    if intent == "timings":
        return (
            f"{clinic['doctor_name']} is available from {clinic['open_time']} to {clinic['close_time']}, "
            f"with break between {clinic['break_start']} and {clinic['break_end']}. Closed: {clinic['closed_days']}.",
            intent,
            appointment_id,
        )

    if intent == "location":
        address = clinic["address"] or clinic["area"]
        return (
            f"{clinic['name']} is at {address}. Reply APPOINTMENT to book tomorrow's slot.",
            intent,
            appointment_id,
        )

    if intent == "services":
        faq = find_faq_answer(conn, clinic["id"], payload.message)
        if faq:
            return (faq, intent, appointment_id)
        return (
            f"{clinic['name']} handles general consultations like fever, cold, cough, BP checks, and follow-ups. "
            "For severe symptoms, please call the clinic directly.",
            intent,
            appointment_id,
        )

    if intent == "cancel":
        create_owner_alert(
            conn,
            clinic["id"],
            "Patient wants to cancel or reschedule",
            f"{payload.patient_name} ({payload.patient_phone}) said: {payload.message}",
        )
        return (
            "I noted your cancellation/reschedule request. The clinic team will confirm shortly.",
            intent,
            appointment_id,
        )

    if intent == "emergency":
        create_owner_alert(
            conn,
            clinic["id"],
            "Urgent patient message",
            f"{payload.patient_name} ({payload.patient_phone}) needs urgent attention: {payload.message}",
        )
        return (
            f"If this is urgent, please call {clinic['name']} directly at {clinic['phone']} or visit the nearest emergency care.",
            intent,
            appointment_id,
        )

    if intent == "booking":
        slot = next_available_slot(conn, clinic)
        appointment_id = create_appointment(
            conn,
            clinic["id"],
            payload.patient_name,
            payload.patient_phone,
            slot,
            payload.message,
            "mock_whatsapp",
        )
        readable = datetime.fromisoformat(slot).strftime("%d %b, %I:%M %p")
        return (
            f"Appointment confirmed for {readable} with {clinic['doctor_name']}. "
            "Owner alert sent. Reply CANCEL if you cannot visit.",
            intent,
            appointment_id,
        )

    conn.execute(
        """
        INSERT INTO leads (clinic_id, patient_name, patient_phone, complaint, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (clinic["id"], payload.patient_name, payload.patient_phone, payload.message, "new", now_iso()),
    )
    create_owner_alert(
        conn,
        clinic["id"],
        "New patient lead captured",
        f"{payload.patient_name} ({payload.patient_phone}) asked: {payload.message}",
    )
    return (
        f"Thanks, {payload.patient_name}. I shared your details with {clinic['doctor_name']}. "
        "The clinic will call you shortly.",
        intent,
        appointment_id,
    )
