import os
import sqlite3
from pathlib import Path


TABLES = [
    "clinics",
    "appointments",
    "leads",
    "conversations",
    "clinic_faqs",
    "owner_alerts",
    "app_settings",
]


def main() -> None:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL is required for Postgres migration.")

    try:
        import psycopg
    except ImportError as exc:
        raise SystemExit("Install psycopg before running migration: python -m pip install psycopg[binary]") from exc

    root = Path(__file__).resolve().parents[1]
    sqlite_path = root / "backend" / "jyutrix_demo.db"
    schema_path = root / "migrations" / "postgres_schema.sql"

    sqlite_conn = sqlite3.connect(sqlite_path)
    sqlite_conn.row_factory = sqlite3.Row

    with psycopg.connect(database_url) as pg_conn:
        with pg_conn.cursor() as cur:
            cur.execute(schema_path.read_text(encoding="utf-8"))
            for table in TABLES:
                rows = sqlite_conn.execute(f"SELECT * FROM {table}").fetchall()
                if not rows:
                    continue
                columns = rows[0].keys()
                placeholders = ", ".join(["%s"] * len(columns))
                column_list = ", ".join(columns)
                updates = ", ".join([f"{col} = EXCLUDED.{col}" for col in columns if col != "id" and col != "key"])
                conflict_key = "key" if table == "app_settings" else "id"
                sql = (
                    f"INSERT INTO {table} ({column_list}) VALUES ({placeholders}) "
                    f"ON CONFLICT ({conflict_key}) DO UPDATE SET {updates}"
                )
                for row in rows:
                    cur.execute(sql, [row[col] for col in columns])
                if "id" in columns:
                    cur.execute(
                        "SELECT setval(pg_get_serial_sequence(%s, 'id'), COALESCE((SELECT MAX(id) FROM " + table + "), 1), true)",
                        (table,),
                    )
            pg_conn.commit()

    sqlite_conn.close()
    print("Migration complete.")


if __name__ == "__main__":
    main()
