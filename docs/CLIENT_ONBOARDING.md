# Jyutrix Clinic AI Client Onboarding

Use this document to onboard a new general clinic from first demo to go-live.

## Goal

Set up a WhatsApp-first AI receptionist that can:

- Answer basic clinic FAQs
- Share doctor timings and consultation fee
- Capture patient name, phone, and complaint
- Book appointments from manual slots
- Send owner alert previews
- Handle English and Telugu messages
- Avoid diagnosis, medicine advice, and unsafe medical claims

## Best Fit Clinic

Start with simple general clinics:

- General Physician
- Pediatrician
- ENT
- Skin Clinic
- Physiotherapy Clinic

Avoid complex workflows in the first version:

- Multi-doctor hospitals
- Diagnostic lab logistics
- Insurance and billing workflows
- Treatment-plan-heavy clinics
- Calendar integration requirements

## Pre-Demo Checklist

Before visiting or calling the clinic owner, prepare:

- Dashboard running locally or deployed
- Mock WhatsApp demo ready
- One sample clinic already configured
- Quick demo buttons tested
- Pricing ready: Starter, Growth, Pro
- Clear explanation: WhatsApp only, no website chat for MVP

## Information To Collect

Collect these from the clinic owner.

### Clinic Profile

- Clinic name
- Doctor name
- Owner name
- Phone / WhatsApp number
- Area
- Full address
- Consultation fee
- Clinic type
- Languages supported

### Doctor Details

- Doctor availability
- Speciality
- Consultation duration
- Walk-in policy
- Emergency handling instruction

### Timings And Slots

- Open time
- Close time
- Break start
- Break end
- Closed days
- Slot duration, usually 15 minutes

Example:

```text
Monday-Saturday
10:00 AM-1:00 PM
5:00 PM-8:00 PM
Sunday closed
15 minute slots
```

### FAQ Answers

Minimum FAQ set:

- Doctor available?
- Clinic timings?
- Consultation fee?
- Appointment available tomorrow?
- Clinic location?
- Walk-ins accepted?
- What services are available?
- What to do in emergency?

Telugu examples:

```text
Doctor eppudu untaru?
Fees entha?
Appointment kavali
Clinic location ekkada?
Tomorrow slot unda?
```

## Dashboard Setup Flow

Follow this order inside the admin dashboard.

1. Open `Clinics`.
2. Create clinic profile.
3. Configure slots.
4. Add FAQs.
5. Open clinic detail page.
6. Confirm plan, fee, timings, and bot status.
7. Open `Conversations`.
8. Run mock WhatsApp flows.
9. Check owner alert preview.
10. Mark clinic as go-live ready.

## Mock WhatsApp Test

Run these demo messages before WhatsApp integration.

```text
fees entha
Doctor eppudu available
Appointment kavali tomorrow fever undi
cancel my appointment
urgent chest pain emergency
clinic location ekkada
```

Expected behavior:

- Fee question returns consultation fee
- Timing question returns doctor timings
- Booking message creates appointment
- Cancel message explains cancellation flow
- Emergency message says contact emergency services / clinic directly
- Location question returns clinic address

## Owner Alert Preview

The clinic owner should see a simple alert like:

```text
New appointment booked
Patient: Ramesh
Phone: +91XXXXXXXXXX
Time: Tomorrow 10:30 AM
Complaint: Fever
Clinic: Kiran Family Clinic
```

Owner alert must be clear enough that the owner does not need to open the dashboard.

## Safety Guardrails

The bot must not:

- Diagnose disease
- Recommend medicine
- Change prescribed treatment
- Handle emergencies as a doctor
- Claim appointment confirmation unless a slot is actually created

The bot can:

- Share clinic info
- Ask for patient details
- Book appointment slots
- Route emergencies to doctor / emergency services
- Answer only from clinic profile and FAQs

Emergency fallback:

```text
This may be urgent. Please call the clinic directly or contact emergency medical services immediately.
```

## Go-Live Checklist

Mark the clinic go-live ready only when all items are complete.

- Clinic details added
- Doctor details added
- Consultation fee added
- Manual slots configured
- FAQs added
- English test passed
- Telugu test passed
- Appointment creation test passed
- Owner alert preview approved
- WhatsApp number confirmed
- Clinic owner accepts pricing
- Payment collected or trial approved

## Three-Tier MVP Plan

### Starter

For small single-doctor clinics.

- Price: Rs 2,999/month
- Setup: Rs 4,999
- WhatsApp FAQ
- Appointment capture
- Owner alerts
- English + Telugu
- Manual slots

### Growth

For clinics that want more follow-up and reporting.

- Price: Rs 5,999/month
- Setup: Rs 9,999
- Everything in Starter
- Better FAQ coverage
- Lead follow-up list
- Weekly appointment report
- Priority support

### Pro

For higher-volume clinics.

- Price: Rs 9,999/month
- Setup: Rs 14,999+
- Everything in Growth
- Multiple doctors or departments later
- Advanced reporting later
- WhatsApp Cloud API later
- Calendar sync later

## First 7 Days After Go-Live

Day 1:

- Monitor every conversation manually.
- Fix wrong or missing FAQ answers.

Day 2-3:

- Check appointment quality.
- Ask owner if alerts are useful.

Day 4-5:

- Add common missing questions.
- Improve Telugu phrases.

Day 6-7:

- Share weekly summary with owner.
- Ask for payment renewal or upgrade.

## Sales Close Script

Simple version:

```text
Doctor garu, patients mostly call or WhatsApp for the same questions: timings, fees, appointment, location.
This bot handles those automatically and sends you alerts when an appointment is booked.
First we run demo mode. If you like it, we connect your WhatsApp.
Starter plan is Rs 2,999 per month with Rs 4,999 setup.
```

## Handoff Notes

Before leaving the clinic, confirm:

- Owner knows this is WhatsApp-first
- Owner knows dashboard login is optional for them
- Owner knows emergency advice is not provided
- Owner knows manual slots are used first
- Owner knows calendar sync comes later

The MVP success metric is simple:

```text
More patient appointments with less owner phone work.
```
