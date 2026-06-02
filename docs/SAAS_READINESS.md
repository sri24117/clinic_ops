# SaaS Readiness Plan

Do not build full SaaS before 3 paid clinic pilots. Use this as the post-validation roadmap.

## SaaS Trigger

Start SaaS foundations only when:

- 3 clinics have paid or committed in writing
- Each clinic completed mock WhatsApp onboarding
- At least 10 real conversations or appointment leads are observed per clinic
- The repeated workflow is confirmed: FAQ, appointment, owner alert

## SaaS V1 Capabilities

Build only what supports paid clinic operations:

- Tenant-aware clinics
- Postgres runtime database
- Strong admin sessions
- Plan and payment tracking
- WhatsApp sandbox integration
- Guarded OpenAI mode
- Deployment on public domain

## Tenant Model

Minimum entities:

- Clinic
- Doctor
- Appointment
- Conversation
- FAQ
- Owner alert
- Plan/payment status

Clinic remains the main tenant boundary for V1.

## Auth Direction

V1 auth:

- Founder/admin login
- Strong password from environment
- Server-issued sessions
- No clinic owner dashboard until owners ask for it

Future auth:

- Clinic owner login
- Role-based access
- Audit logs

## Database Direction

Demo mode:

- SQLite is acceptable
- No real patient-sensitive data

Pilot SaaS:

- Move to Postgres
- Use `DATABASE_URL`
- Keep migration script available
- Back up before schema changes

## AI Direction

OpenAI guarded mode must:

- Answer only from clinic profile and FAQs
- Refuse diagnosis
- Refuse medicine advice
- Use emergency fallback
- Support English and Telugu
- Log fallback cases for FAQ improvement

## WhatsApp Direction

Order:

1. Mock WhatsApp demo
2. Twilio sandbox pilot
3. Webhook per clinic
4. WhatsApp Cloud API after stable demand

Do not connect WhatsApp before:

- Mock test passed
- Owner alert approved
- Clinic owner confirms WhatsApp number

## Billing Direction

Track:

- Plan
- Monthly price
- Setup fee
- Payment status
- Renewal date
- Trial end date
- Churn risk

Do not build complex subscription automation before manual payments prove demand.

## SaaS V1 Acceptance

SaaS V1 is ready when:

- Public app runs reliably
- Postgres stores live data
- Admin login is secure
- Clinic onboarding is repeatable
- WhatsApp pilot works for at least one clinic
- AI responses stay inside guardrails
- Payment status is visible per clinic
