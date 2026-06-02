from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse

from ..database import connect, now_iso, row_to_dict
from ..schemas import MockMessage
from ..services import build_reply, get_clinic


router = APIRouter(prefix="/webhook")


@router.post("/whatsapp/{clinic_id}", response_class=PlainTextResponse)
async def whatsapp_webhook(clinic_id: int, request: Request) -> PlainTextResponse:
    form = await request.form()
    phone = str(form.get("From", "")).replace("whatsapp:", "") or "+910000000000"
    if len(phone) < 6:
        phone = "+910000000000"
    message = str(form.get("Body", "")).strip()
    name = str(form.get("ProfileName", "")).strip() or "WhatsApp Patient"

    if not message:
        return PlainTextResponse("")

    with connect() as conn:
        clinic = get_clinic(conn, clinic_id)
        payload = MockMessage(
            clinic_id=clinic_id,
            patient_name=name,
            patient_phone=phone,
            message=message,
        )
        reply, intent, _appointment_id = build_reply(conn, clinic, payload)
        conn.execute(
            """
            INSERT INTO conversations (
                clinic_id, patient_name, patient_phone, channel, last_message,
                bot_reply, intent, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (clinic_id, name, phone, "whatsapp_webhook", message, reply, intent, "handled", now_iso()),
        )
        conn.commit()

    escaped = reply.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return PlainTextResponse(f"<Response><Message>{escaped}</Message></Response>", media_type="application/xml")
