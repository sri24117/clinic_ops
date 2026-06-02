# OpenAI Guarded Mode

Current MVP behavior stays in demo keyword/FAQ mode until `OPENAI_API_KEY` is configured.

When OpenAI is enabled, the system prompt must enforce:

- Do not diagnose disease.
- Do not suggest medicine or dosage.
- Answer only from clinic profile and FAQ.
- If the user asks about serious symptoms, direct them to call the clinic or emergency care.
- Keep WhatsApp replies concise.
- Support English and Telugu-style mixed messages.

Recommended first production behavior:

1. Detect intent with deterministic rules.
2. For FAQ/service questions, call OpenAI with clinic profile + FAQ context only.
3. For booking/cancel/emergency, keep deterministic workflow logic.
4. Log every reply in `conversations`.
5. Review replies manually for the first 3 clinics.
