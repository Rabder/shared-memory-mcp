"""Apply migrations/*.sql in order, skipping ones already applied."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    conn.execute(
        "create table if not exists schema_migrations "
        "(name text primary key, applied_at timestamptz not null default now())"
    )
    applied = {row[0] for row in conn.execute("select name from schema_migrations")}
    for path in sorted((ROOT / "migrations").glob("*.sql")):
        if path.name in applied:
            print(f"skip   {path.name}")
            continue
        conn.execute(path.read_text())
        conn.execute("insert into schema_migrations (name) values (%s)", (path.name,))
        print(f"apply  {path.name}")
    # leaving the `with` block commits everything above as one transaction
