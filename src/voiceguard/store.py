import json
import sqlite3
from pathlib import Path
from .models import AuditResult

class AuditStore:
    def __init__(self, db_path: str = "voiceguard.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True) if self.db_path != ":memory:" else None
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS audits (
                call_id TEXT PRIMARY KEY, result_json TEXT NOT NULL
            )""")

    def get(self, call_id: str):
        with self._connect() as con:
            row = con.execute("SELECT result_json FROM audits WHERE call_id=?", (call_id,)).fetchone()
        return AuditResult.model_validate_json(row[0]) if row else None

    def put_if_absent(self, result: AuditResult) -> AuditResult:
        with self._connect() as con:
            con.execute("INSERT OR IGNORE INTO audits(call_id, result_json) VALUES (?, ?)",
                        (result.call_id, result.model_dump_json()))
        return self.get(result.call_id)
