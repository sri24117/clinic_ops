# Feature Branch Roadmap

Use this roadmap to keep intern and founder work clean. Do not push directly to `master`.

## Current Stable Branch

`master`

Purpose:

- Stable MVP baseline
- Demo-safe code only
- Branch from here for focused work

## Week 1 Branches

### `codex/ui-demo-polish`

Goal: make every screen demo-ready.

Build:

- Dashboard visual QA
- Clinics screen polish
- Appointments screen polish
- Conversations screen polish
- Settings screen polish
- Dark/light mode QA
- Mobile/tablet layout fixes

Acceptance:

- No visible overflow
- No old internal copy
- No broken cards or cramped text
- Demo can run without apologizing for UI

### `codex/demo-flow`

Goal: make clinic demos fast and repeatable.

Build:

- Stronger quick demo buttons
- One clear demo result panel
- Appointment-created confirmation
- Owner alert preview after demo
- Demo script cues inside UI where useful

Acceptance:

- Full demo completes in under 2 minutes
- Patient message, bot reply, appointment, and owner alert are visible

### `codex/onboarding-readiness`

Goal: make every clinic readiness state obvious.

Build:

- Per-clinic readiness score
- Profile, slots, FAQs, mock test, owner alert, WhatsApp, payment checklist
- Status: Not ready, Demo ready, Go-live ready

Acceptance:

- Founder can see which clinics are ready without opening docs
- Intern can onboard from checklist alone

### `codex/deploy-demo`

Goal: prepare public demo deployment.

Build:

- Deployment env checklist
- Strong admin password requirement
- Render/Railway smoke test steps
- Public demo URL instructions

Acceptance:

- App can be opened from a public URL for clinic visits
- SQLite remains acceptable for demos only

## After 3 Paid Clinics

### `codex/postgres-runtime`

Switch runtime persistence from SQLite demo mode to Postgres.

### `codex/tenant-auth`

Add tenant-aware clinic access and safer admin sessions.

### `codex/whatsapp-sandbox`

Connect Twilio sandbox per clinic.

### `codex/openai-guarded-mode`

Use OpenAI only with clinic profile, FAQs, and strict medical guardrails.

### `codex/billing-plans`

Track plan, payment status, setup fee, renewal date, and churn risk.

## Merge Rules

Before merge:

- `node --check frontend/app.js`
- `python -m compileall backend scripts`
- Local login works
- Mock WhatsApp booking works
- Appointment appears
- Owner alert preview works
- Dark and light modes checked
- Mobile width visually checked

Do not merge:

- Broken demo flow
- Medical advice behavior
- Unreviewed WhatsApp/OpenAI changes
- Any branch that requires real patient data to test
