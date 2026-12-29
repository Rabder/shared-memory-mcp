"""Database access: one connection pool shared by every tool.

Usage:
    from server.db import connection

    with connection() as conn:
        conn.execute("insert ...")
        conn.execute("update ...")
    # Block finished -> both statements commit together.
    # Block raised   -> both are rolled back; nothing is half-written.
"""
import atexit
import os
from pathlib import Path

from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

# Explicit path: load_dotenv() alone searches from the caller's folder, not the project.
load_dotenv(Path(__file__).parent.parent / ".env")

_pool: ConnectionPool | None = None


def connection():
    """Borrow a connection from the pool for one transaction."""
    global _pool
    if _pool is None:  # created on first use, so importing this module never touches the network
        _pool = ConnectionPool(
            os.environ["DATABASE_URL"],
            min_size=1,  # keep one connection warm
            max_size=5,  # well under the Supabase free-plan pooler limit
            kwargs={"row_factory": dict_row},  # rows come back as dicts: {"id": 1, "type": ...}
            check=ConnectionPool.check_connection,  # replace connections Supabase dropped while idle
            open=True,
        )
        atexit.register(_pool.close)  # shut the pool down cleanly when the program exits
    return _pool.connection()
