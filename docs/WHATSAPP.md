# WhatsApp Sandbox Setup

Webhook route:

```text
POST /webhook/whatsapp/{clinic_id}
```

For Twilio Sandbox, configure:

```text
https://your-domain/webhook/whatsapp/1
```

Required environment variables:

```text
TWILIO_ACCOUNT_SID
TWILIO_AUTH_TOKEN
TWILIO_WHATSAPP_FROM
```

MVP rule:

- Use mock WhatsApp inside the dashboard before connecting any clinic.
- Connect Twilio sandbox for pilot clinics.
- Move to Meta WhatsApp Cloud API only after paid validation.

The webhook already stores inbound conversations and returns TwiML-style XML replies.
