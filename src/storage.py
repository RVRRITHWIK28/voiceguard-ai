import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src.models import AuditResult


class AuditStore:
    def __init__(self, db_path: str):
        self.db_path = db_path

        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    call_id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    finding_count INTEGER NOT NULL,
                    policy_version TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10)

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def save(self, result: AuditResult):
        self.save_many([result])

    def save_many(self, results: list[AuditResult]):
        if not results:
            return

        rows = [
            (
                r.call_id,
                r.agent_id,
                r.status,
                r.risk_score,
                r.finding_count,
                r.policy_version,
                r.model_dump_json(),
            )
            for r in results
        ]

        with self._connect() as conn:
            conn.executemany("""
                INSERT INTO audits (
                    call_id, agent_id, status, risk_score,
                    finding_count, policy_version, result_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(call_id) DO UPDATE SET
                    agent_id=excluded.agent_id,
                    status=excluded.status,
                    risk_score=excluded.risk_score,
                    finding_count=excluded.finding_count,
                    policy_version=excluded.policy_version,
                    result_json=excluded.result_json
            """, rows)

    def get(self, call_id: str):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT result_json FROM audits WHERE call_id = ?",
                (call_id,)
            ).fetchone()

        return json.loads(row[0]) if row else None

    def list_recent(self, limit: int = 100):
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT call_id, agent_id, status, risk_score,
                       finding_count, policy_version, created_at
                FROM audits
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        keys = [
            "call_id", "agent_id", "status", "risk_score",
            "finding_count", "policy_version", "created_at"
        ]

        return [dict(zip(keys, row)) for row in rows]
