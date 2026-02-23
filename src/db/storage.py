import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


class ExtractionStorage:
    def __init__(self) -> None:
        db_path = os.getenv("EXTRACTIONS_DB_PATH", "data/extractions.db")
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS extractions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_type TEXT NOT NULL,
                    source_name TEXT,
                    raw_text TEXT NOT NULL,
                    cleaned_text TEXT NOT NULL,
                    entities_json TEXT NOT NULL,
                    confidence_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save(self, source_type: str, source_name: str, raw_text: str, result: Dict[str, Any]) -> Dict[str, Any]:
        created_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO extractions (
                    source_type, source_name, raw_text, cleaned_text, entities_json, confidence_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_type,
                    source_name,
                    raw_text,
                    result["cleaned_text"],
                    json.dumps(result["entities"]),
                    json.dumps(result["confidence"]),
                    created_at,
                ),
            )
            conn.commit()
            extraction_id = cursor.lastrowid

        return {"extraction_id": extraction_id, "created_at": created_at}

    def get_recent(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, source_type, source_name, raw_text, cleaned_text, entities_json, confidence_json, created_at
                FROM extractions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        records = []
        for row in rows:
            records.append(
                {
                    "extraction_id": row["id"],
                    "source_type": row["source_type"],
                    "source_name": row["source_name"],
                    "raw_text": row["raw_text"],
                    "cleaned_text": row["cleaned_text"],
                    "entities": json.loads(row["entities_json"]),
                    "confidence": json.loads(row["confidence_json"]),
                    "created_at": row["created_at"],
                }
            )
        return records
