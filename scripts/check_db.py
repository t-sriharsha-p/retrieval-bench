"""Phase 0 check: can this machine reach the Neon database, and is pgvector enabled?

Prints only OK or FAIL (plus the exception class name on failure).
It never prints the connection string, because exception messages can contain the host.
"""
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv


def main() -> int:
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("FAIL: DATABASE_URL is not set (copy .env.example to .env and fill it in)")
        return 1

    try:
        # prepare_threshold=None: Neon's pooled endpoint (PgBouncer, transaction mode)
        # does not support prepared statements. See CLAUDE.md section 3.
        with psycopg.connect(url, prepare_threshold=None, connect_timeout=30) as conn:
            row = conn.execute(
                "SELECT 1 FROM pg_extension WHERE extname = 'vector'"
            ).fetchone()
    except Exception as exc:  # broad on purpose: print the class name only, never the message
        print(f"FAIL: could not connect ({type(exc).__name__})")
        return 1

    if row is None:
        print("FAIL: connected, but the vector extension is not enabled")
        return 1

    print("OK: connected, vector extension present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
