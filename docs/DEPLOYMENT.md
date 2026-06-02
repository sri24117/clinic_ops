# Deployment

Recommended MVP deployment:

- Backend + frontend: FastAPI app served on Render, Railway, Fly, or VPS.
- Static frontend: served from FastAPI `/static`.
- Domain: `app.jyutrix.in`.
- Database: start local SQLite for demos, move to Postgres before real clinic data.

Render flow:

1. Push repo to GitHub.
2. Create Render web service from `render.yaml`.
3. Set `JYUTRIX_ADMIN_PASSWORD`.
4. Set `APP_DOMAIN=app.jyutrix.in`.
5. Add `OPENAI_API_KEY` only when guarded AI mode is ready.
6. Add Twilio variables only when WhatsApp sandbox is ready.

Production warning:

SQLite is fine for demos. For real clinic data, migrate tables to Postgres and add proper server-side auth before onboarding paying clinics.

## Auth

The MVP now uses a server-issued bearer token after login. Set a strong `JYUTRIX_ADMIN_PASSWORD` in production and change the password from Settings after first login.

## Postgres Migration

1. Create a Postgres database.
2. Set `DATABASE_URL`.
3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Run:

```powershell
python scripts/migrate_sqlite_to_postgres.py
```

The app still runs on SQLite locally. Treat the migration script as the first production bridge before replacing the runtime DB provider.
