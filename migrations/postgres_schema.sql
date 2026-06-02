CREATE TABLE IF NOT EXISTS clinics (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    owner_name TEXT NOT NULL,
    doctor_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    area TEXT NOT NULL,
    address TEXT NOT NULL DEFAULT '',
    consultation_fee INTEGER NOT NULL,
    open_time TEXT NOT NULL,
    close_time TEXT NOT NULL,
    break_start TEXT NOT NULL,
    break_end TEXT NOT NULL,
    closed_days TEXT NOT NULL DEFAULT 'Sunday',
    slot_duration INTEGER NOT NULL DEFAULT 15,
    languages TEXT NOT NULL,
    bot_status TEXT NOT NULL,
    plan TEXT NOT NULL,
    mrr INTEGER NOT NULL,
    setup_fee INTEGER NOT NULL DEFAULT 4999
);

CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    clinic_id INTEGER NOT NULL REFERENCES clinics(id),
    patient_name TEXT NOT NULL,
    patient_phone TEXT NOT NULL,
    scheduled_at TEXT NOT NULL,
    complaint TEXT,
    status TEXT NOT NULL,
    source TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    clinic_id INTEGER NOT NULL REFERENCES clinics(id),
    patient_name TEXT NOT NULL,
    patient_phone TEXT NOT NULL,
    complaint TEXT,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    clinic_id INTEGER NOT NULL REFERENCES clinics(id),
    patient_name TEXT NOT NULL,
    patient_phone TEXT NOT NULL,
    channel TEXT NOT NULL,
    last_message TEXT NOT NULL,
    bot_reply TEXT NOT NULL,
    intent TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS clinic_faqs (
    id SERIAL PRIMARY KEY,
    clinic_id INTEGER NOT NULL REFERENCES clinics(id),
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    category TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS owner_alerts (
    id SERIAL PRIMARY KEY,
    clinic_id INTEGER NOT NULL REFERENCES clinics(id),
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
