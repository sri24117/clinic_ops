from __future__ import annotations

import os

from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_auth
from ..config import PLAN_PRICING
from ..database import connect, now_iso, row_to_dict
from ..schemas import AppointmentCreate, AppointmentUpdate, ClinicCreate, ClinicUpdate, FaqCreate, MockMessage, SlotConfig
from ..services import build_reply, create_appointment, create_owner_alert, get_clinic


router = APIRouter(prefix="/api", dependencies=[Depends(require_auth)])


def clinic_checklist(conn, clinic_id: int) -> list[dict]:
    clinic = get_clinic(conn, clinic_id)
    faq_count = conn.execute("SELECT COUNT(*) AS total FROM clinic_faqs WHERE clinic_id = ?", (clinic_id,)).fetchone()["total"]
    mock_count = conn.execute("SELECT COUNT(*) AS total FROM conversations WHERE clinic_id = ?", (clinic_id,)).fetchone()["total"]
    return [
        {"label": "Clinic details added", "done": all([clinic["name"], clinic["doctor_name"], clinic["phone"], clinic["area"]])},
        {"label": "Slots configured", "done": all([clinic["open_time"], clinic["close_time"], clinic["slot_duration"]])},
        {"label": "FAQs added", "done": faq_count >= 3},
        {"label": "Mock test passed", "done": mock_count > 0},
        {"label": "WhatsApp connected", "done": bool(os.getenv("TWILIO_ACCOUNT_SID") or os.getenv("META_WHATSAPP_TOKEN"))},
        {"label": "Go-live ready", "done": False},
    ]


@router.get("/summary")
def summary() -> dict:
    with connect() as conn:
        clinics = conn.execute("SELECT COUNT(*) AS total FROM clinics").fetchone()["total"]
        active_bots = conn.execute("SELECT COUNT(*) AS total FROM clinics WHERE bot_status = 'active'").fetchone()["total"]
        appointments = conn.execute("SELECT COUNT(*) AS total FROM appointments").fetchone()["total"]
        leads = conn.execute("SELECT COUNT(*) AS total FROM leads").fetchone()["total"]
        conversations = conn.execute("SELECT COUNT(*) AS total FROM conversations").fetchone()["total"]
        mrr = conn.execute("SELECT COALESCE(SUM(mrr), 0) AS total FROM clinics").fetchone()["total"]
        return {
            "clinics": clinics,
            "active_bots": active_bots,
            "appointments": appointments,
            "leads": leads,
            "conversations": conversations,
            "mrr": mrr,
        }


@router.get("/clinics")
def clinics() -> list[dict]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM clinics ORDER BY id").fetchall()
        return [row_to_dict(row) for row in rows]


@router.get("/clinics/{clinic_id}")
def clinic_detail(clinic_id: int) -> dict:
    with connect() as conn:
        clinic = row_to_dict(get_clinic(conn, clinic_id))
        faqs = conn.execute("SELECT * FROM clinic_faqs WHERE clinic_id = ? ORDER BY id DESC", (clinic_id,)).fetchall()
        appointments = conn.execute(
            "SELECT * FROM appointments WHERE clinic_id = ? ORDER BY scheduled_at DESC LIMIT 8",
            (clinic_id,),
        ).fetchall()
        return {
            "clinic": clinic,
            "faqs": [row_to_dict(row) for row in faqs],
            "appointments": [row_to_dict(row) for row in appointments],
            "checklist": clinic_checklist(conn, clinic_id),
        }


@router.post("/clinics")
def create_clinic(payload: ClinicCreate) -> dict:
    pricing = PLAN_PRICING.get(payload.plan, PLAN_PRICING["Starter"])
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO clinics (
                name, owner_name, doctor_name, phone, area, address,
                consultation_fee, open_time, close_time, break_start, break_end,
                closed_days, slot_duration, languages, bot_status, plan, mrr, setup_fee
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.name,
                payload.owner_name,
                payload.doctor_name,
                payload.phone,
                payload.area,
                payload.address,
                payload.consultation_fee,
                payload.open_time,
                payload.close_time,
                payload.break_start,
                payload.break_end,
                payload.closed_days,
                payload.slot_duration,
                payload.languages,
                "active",
                payload.plan,
                pricing["mrr"],
                pricing["setup_fee"],
            ),
        )
        clinic_id = int(cursor.lastrowid)
        default_faqs = [
            ("What are the clinic timings?", f"{payload.doctor_name} is available from {payload.open_time} to {payload.close_time}.", "Timings"),
            ("What is the consultation fee?", f"Consultation fee is Rs {payload.consultation_fee}.", "Fees"),
            ("Where is the clinic located?", payload.address or payload.area, "Location"),
            ("Can I book appointment tomorrow?", "Yes. Reply with APPOINTMENT and the bot will book the next available slot.", "Appointments"),
        ]
        conn.executemany(
            "INSERT INTO clinic_faqs (clinic_id, question, answer, category, created_at) VALUES (?, ?, ?, ?, ?)",
            [(clinic_id, question, answer, category, now_iso()) for question, answer, category in default_faqs],
        )
        create_owner_alert(
            conn,
            clinic_id,
            "Clinic onboarded in demo mode",
            f"{payload.name} is ready for mock WhatsApp testing on the {payload.plan} plan.",
        )
        conn.commit()
        return {"id": clinic_id, "status": "active", "mrr": pricing["mrr"], "setup_fee": pricing["setup_fee"]}


@router.put("/clinics/{clinic_id}")
def update_clinic(clinic_id: int, payload: ClinicUpdate) -> dict:
    allowed = payload.model_dump(exclude_unset=True)
    if not allowed:
        return {"clinic_id": clinic_id, "status": "unchanged"}
    pricing = PLAN_PRICING.get(allowed.get("plan", ""), None)
    if pricing:
        allowed["mrr"] = pricing["mrr"]
        allowed["setup_fee"] = pricing["setup_fee"]
    assignments = ", ".join([f"{key} = ?" for key in allowed.keys()])
    values = list(allowed.values()) + [clinic_id]
    with connect() as conn:
        get_clinic(conn, clinic_id)
        conn.execute(f"UPDATE clinics SET {assignments} WHERE id = ?", values)
        create_owner_alert(conn, clinic_id, "Clinic profile updated", "Clinic profile, plan, or bot settings were updated in admin.")
        conn.commit()
        return {"clinic_id": clinic_id, "status": "updated"}


@router.put("/clinics/{clinic_id}/slots")
def update_slots(clinic_id: int, payload: SlotConfig) -> dict:
    with connect() as conn:
        get_clinic(conn, clinic_id)
        conn.execute(
            """
            UPDATE clinics
            SET open_time = ?, close_time = ?, break_start = ?, break_end = ?,
                closed_days = ?, slot_duration = ?
            WHERE id = ?
            """,
            (
                payload.open_time,
                payload.close_time,
                payload.break_start,
                payload.break_end,
                payload.closed_days,
                payload.slot_duration,
                clinic_id,
            ),
        )
        create_owner_alert(
            conn,
            clinic_id,
            "Slot configuration updated",
            f"Slots now run {payload.open_time}-{payload.close_time}, break {payload.break_start}-{payload.break_end}, duration {payload.slot_duration} min.",
        )
        conn.commit()
        return {"clinic_id": clinic_id, "status": "updated"}


@router.get("/clinics/{clinic_id}/faqs")
def get_faqs(clinic_id: int) -> list[dict]:
    with connect() as conn:
        get_clinic(conn, clinic_id)
        rows = conn.execute(
            "SELECT * FROM clinic_faqs WHERE clinic_id = ? ORDER BY id DESC",
            (clinic_id,),
        ).fetchall()
        return [row_to_dict(row) for row in rows]


@router.post("/faqs")
def add_faq(payload: FaqCreate) -> dict:
    with connect() as conn:
        get_clinic(conn, payload.clinic_id)
        cursor = conn.execute(
            """
            INSERT INTO clinic_faqs (clinic_id, question, answer, category, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (payload.clinic_id, payload.question, payload.answer, payload.category, now_iso()),
        )
        conn.commit()
        return {"id": int(cursor.lastrowid), "status": "created"}


@router.get("/appointments")
def appointments() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT appointments.*, clinics.name AS clinic_name, clinics.doctor_name
            FROM appointments
            JOIN clinics ON clinics.id = appointments.clinic_id
            ORDER BY appointments.scheduled_at ASC
            """
        ).fetchall()
        return [row_to_dict(row) for row in rows]


@router.post("/appointments")
def add_appointment(payload: AppointmentCreate) -> dict:
    with connect() as conn:
        get_clinic(conn, payload.clinic_id)
        appointment_id = create_appointment(
            conn,
            payload.clinic_id,
            payload.patient_name,
            payload.patient_phone,
            payload.scheduled_at,
            payload.complaint,
            payload.source,
        )
        conn.commit()
        return {"id": appointment_id, "status": "booked"}


@router.patch("/appointments/{appointment_id}")
def update_appointment(appointment_id: int, payload: AppointmentUpdate) -> dict:
    allowed = payload.model_dump(exclude_unset=True)
    if not allowed:
        return {"id": appointment_id, "status": "unchanged"}
    assignments = ", ".join([f"{key} = ?" for key in allowed.keys()])
    values = list(allowed.values()) + [appointment_id]
    with connect() as conn:
        appt = conn.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,)).fetchone()
        if not appt:
            raise HTTPException(status_code=404, detail="Appointment not found")
        conn.execute(f"UPDATE appointments SET {assignments} WHERE id = ?", values)
        status = allowed.get("status", appt["status"])
        create_owner_alert(
            conn,
            appt["clinic_id"],
            "Appointment updated",
            f"{appt['patient_name']} appointment changed to {status}.",
        )
        conn.commit()
        return {"id": appointment_id, "status": status}


@router.get("/conversations")
def conversations() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT conversations.*, clinics.name AS clinic_name
            FROM conversations
            JOIN clinics ON clinics.id = conversations.clinic_id
            ORDER BY conversations.id DESC
            LIMIT 30
            """
        ).fetchall()
        return [row_to_dict(row) for row in rows]


@router.get("/alerts")
def alerts() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT owner_alerts.*, clinics.name AS clinic_name
            FROM owner_alerts
            JOIN clinics ON clinics.id = owner_alerts.clinic_id
            ORDER BY owner_alerts.id DESC
            LIMIT 30
            """
        ).fetchall()
        return [row_to_dict(row) for row in rows]


@router.post("/mock-whatsapp")
def mock_whatsapp(payload: MockMessage) -> dict:
    with connect() as conn:
        clinic = get_clinic(conn, payload.clinic_id)
        reply, intent, appointment_id = build_reply(conn, clinic, payload)
        conn.execute(
            """
            INSERT INTO conversations (
                clinic_id, patient_name, patient_phone, channel, last_message,
                bot_reply, intent, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.clinic_id,
                payload.patient_name,
                payload.patient_phone,
                "mock_whatsapp",
                payload.message,
                reply,
                intent,
                "handled" if intent != "lead" else "owner_alerted",
                now_iso(),
            ),
        )
        conn.commit()
        return {
            "clinic": row_to_dict(clinic),
            "reply": reply,
            "intent": intent,
            "appointment_id": appointment_id,
            "owner_alert": appointment_id is not None or intent in ["lead", "cancel", "emergency"],
        }


@router.get("/export/state")
def export_state() -> dict:
    with connect() as conn:
        return {
            "summary": summary(),
            "clinics": [row_to_dict(row) for row in conn.execute("SELECT * FROM clinics").fetchall()],
            "appointments": [row_to_dict(row) for row in conn.execute("SELECT * FROM appointments").fetchall()],
            "conversations": [row_to_dict(row) for row in conn.execute("SELECT * FROM conversations").fetchall()],
            "leads": [row_to_dict(row) for row in conn.execute("SELECT * FROM leads").fetchall()],
            "faqs": [row_to_dict(row) for row in conn.execute("SELECT * FROM clinic_faqs").fetchall()],
            "alerts": [row_to_dict(row) for row in conn.execute("SELECT * FROM owner_alerts").fetchall()],
        }


@router.get("/integrations/status")
def integration_status() -> dict:
    openai_ready = bool(os.getenv("OPENAI_API_KEY"))
    twilio_ready = bool(os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"))
    meta_ready = bool(os.getenv("META_WHATSAPP_TOKEN"))
    database_url = os.getenv("DATABASE_URL", "sqlite-local")
    return {
        "admin_login": True,
        "openai_guarded_mode": "ready" if openai_ready else "disabled_missing_key",
        "openai_configured": openai_ready,
        "twilio_sandbox": "ready" if twilio_ready else "disabled_missing_keys",
        "meta_whatsapp": "ready" if meta_ready else "planned",
        "database": "postgres" if database_url.startswith("postgres") else "sqlite-local",
        "deployment_target": os.getenv("DEPLOYMENT_TARGET", "local"),
        "domain": os.getenv("APP_DOMAIN", "app.jyutrix.in"),
    }
