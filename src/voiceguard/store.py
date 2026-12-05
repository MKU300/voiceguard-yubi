
import sqlite3
from pathlib import Path
from .models import AuditResult


class AuditStore:
    def __init__(self, db_path: str = "voiceguard.db"):
        self.db_path = db_path
        self._memory_connection = None

        if self.db_path == ":memory:":
            self._memory_connection = sqlite3.connect(
                ":memory:",
                check_same_thread=False
            )

        self._init_db()

    def _connect(self):
        if self._memory_connection is not None:
            return self._memory_connection

        return sqlite3.connect(self.db_path)

    def _init_db(self):
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(
                parents=True,
                exist_ok=True
            )

        with self._connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    result_json TEXT NOT NULL,
                    transcript TEXT NOT NULL DEFAULT ''
                )
            """)

            # Add the transcript column to databases created by older versions.
            columns = {
                row[1]
                for row in con.execute(
                    "PRAGMA table_info(audits)"
                ).fetchall()
            }

            if "transcript" not in columns:
                con.execute("""
                    ALTER TABLE audits
                    ADD COLUMN transcript TEXT NOT NULL DEFAULT ''
                """)

    def get(self, call_id: str):
        with self._connect() as con:
            row = con.execute(
                "SELECT result_json FROM audits WHERE call_id = ?",
                (call_id,)
            ).fetchone()

        return AuditResult.model_validate_json(row[0]) if row else None

    def get_transcript(self, call_id: str):
        with self._connect() as con:
            row = con.execute(
                "SELECT transcript FROM audits WHERE call_id = ?",
                (call_id,)
            ).fetchone()

        return row[0] if row else None

    def put_if_absent(
        self,
        result: AuditResult,
        transcript: str = ""
    ) -> AuditResult:
        with self._connect() as con:
            con.execute(
                """
                INSERT OR IGNORE INTO audits(
                    call_id, result_json, transcript
                )
                VALUES (?, ?, ?)
                """,
                (
                    result.call_id,
                    result.model_dump_json(),
                    transcript
                )
            )

        return self.get(result.call_id)

    def list_recent(self, limit: int = 100):
        """Return the most recently inserted audit records."""
        limit = max(1, min(int(limit), 500))
        with self._connect() as con:
            rows = con.execute(
                "SELECT result_json FROM audits ORDER BY rowid DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [AuditResult.model_validate_json(row[0]) for row in rows]
