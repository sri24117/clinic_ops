# Jyutrix Clinic AI Receptionist MVP

Minimal market-ready prototype for general clinics in Hyderabad.

## MVP Focus

- Niche: general clinics
- Channel: WhatsApp only
- Dashboard: admin/operator dashboard first
- Slots: manual clinic schedule
- Languages: English + Telugu demo phrases
- AI and messaging: demo mode first, OpenAI/Twilio later

## What Works

- FastAPI backend with local SQLite demo data
- Simple admin login
- Clinic list with manual timings and plan status
- Clinic detail/edit workflow
- Onboarding checklist
- Appointment schedule
- Appointment status/reschedule actions
- Recent conversation tracking
- Mock WhatsApp flow that creates appointments or captures leads
- Quick demo flows for fees, timings, booking, cancellation, emergency, and location
- Owner alert preview
- Twilio webhook scaffold at `/webhook/whatsapp/{clinic_id}`

## Run

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Open:

```text
http://127.0.0.1:8000
```

Default local admin password:

```text
jyutrix-admin
```

Set `JYUTRIX_ADMIN_PASSWORD` before deployment.

## Demo Script

1. Pick a clinic.
2. Send: `Appointment kavali tomorrow fever undi`
3. Show the bot reply.
4. Show the appointment count increase.
5. Show the appointment in the schedule.
6. Explain that Twilio/OpenAI can replace demo mode after the first clinic validates the workflow.

## Next Build Steps

1. Add server-side auth middleware before production.
2. Move SQLite tables to Postgres.
3. Enable OpenAI guarded mode after `OPENAI_API_KEY` is configured.
4. Connect Twilio sandbox for the first pilot clinic.
5. Deploy to `app.jyutrix.in`.

## Docs

- `docs/ONBOARDING.md`
- `docs/OPENAI_GUARDRAILS.md`
- `docs/WHATSAPP.md`
- `docs/DEPLOYMENT.md`
