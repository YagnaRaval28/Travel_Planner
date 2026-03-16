import hashlib
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = ROOT_DIR / "data" / "travel_memory.db"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_query(query: str) -> str:
    lowered = (query or "").strip().lower()
    return re.sub(r"\s+", " ", lowered)


def _cache_key(query: str) -> str:
    normalized = _normalize_query(query)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class MemoryStore:
    def __init__(self, db_path: str | Path | None = None) -> None:
        target = Path(db_path) if db_path else DEFAULT_DB_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        self._db_path = str(target)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS query_memory (
                    cache_key TEXT PRIMARY KEY,
                    raw_query TEXT NOT NULL,
                    normalized_query TEXT NOT NULL,
                    response_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    hit_count INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.commit()

    def get(self, query: str) -> dict[str, Any] | None:
        key = _cache_key(query)
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT cache_key, response_json, created_at, updated_at, hit_count
                FROM query_memory
                WHERE cache_key = ?
                """,
                (key,),
            ).fetchone()

            if not row:
                return None

            conn.execute(
                """
                UPDATE query_memory
                SET hit_count = hit_count + 1, updated_at = ?
                WHERE cache_key = ?
                """,
                (_utc_now_iso(), key),
            )
            conn.commit()

        try:
            payload = json.loads(row["response_json"])
        except json.JSONDecodeError:
            return None

        if not isinstance(payload, dict):
            return None

        payload["memory_hit"] = True
        payload["memory_cached_at"] = row["created_at"]
        return payload

    def set(self, query: str, response: dict[str, Any]) -> None:
        key = _cache_key(query)
        normalized_query = _normalize_query(query)
        now_iso = _utc_now_iso()
        response_copy = dict(response)
        response_copy["memory_hit"] = False
        response_copy["memory_cached_at"] = now_iso
        response_json = json.dumps(response_copy, ensure_ascii=True)

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO query_memory (
                    cache_key,
                    raw_query,
                    normalized_query,
                    response_json,
                    created_at,
                    updated_at,
                    hit_count
                )
                VALUES (?, ?, ?, ?, ?, ?, 0)
                ON CONFLICT(cache_key) DO UPDATE SET
                    raw_query = excluded.raw_query,
                    normalized_query = excluded.normalized_query,
                    response_json = excluded.response_json,
                    updated_at = excluded.updated_at
                """,
                (
                    key,
                    query,
                    normalized_query,
                    response_json,
                    now_iso,
                    now_iso,
                ),
            )
            conn.commit()

