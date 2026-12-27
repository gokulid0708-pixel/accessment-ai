"""Real ACID SQLite document repository for zero-config local execution.

Stores all 17+ ACCESSMATE AI collections in indexed SQLite tables with JSON payloads
so every write, update, ownership check, and audit log persists genuinely on disk.
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from app.db.repository import COLLECTIONS
from app.security import utc_now_iso


class SQLiteRepository:
    mode = "sqlite"

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        await asyncio.to_thread(self._create_schema)

    def _create_schema(self) -> None:
        assert self._conn is not None
        cur = self._conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL;")
        cur.execute("PRAGMA foreign_keys=ON;")
        for coll in COLLECTIONS:
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {coll} (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    slug TEXT,
                    email TEXT,
                    category TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    deleted_at TEXT,
                    data TEXT NOT NULL
                )
                """
            )
            cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{coll}_user ON {coll}(user_id)")
            cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{coll}_created ON {coll}(created_at)")
            cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{coll}_slug ON {coll}(slug)")
            cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{coll}_email ON {coll}(email)")
        self._conn.commit()

    async def close(self) -> None:
        if self._conn:
            await asyncio.to_thread(self._conn.close)
            self._conn = None

    async def ping(self) -> bool:
        if not self._conn:
            return False
        try:
            async with self._lock:
                self._conn.execute("SELECT 1").fetchone()
            return True
        except Exception:
            return False

    def _validate_collection(self, collection: str) -> None:
        if collection not in COLLECTIONS:
            raise ValueError(f"Unknown collection: {collection}")

    def _matches(self, doc: dict[str, Any], filters: dict[str, Any] | None) -> bool:
        if not filters:
            return True
        for k, v in filters.items():
            if k == "deleted_at" and v is None:
                if doc.get("deleted_at") is not None:
                    return False
                continue
            if doc.get(k) != v:
                return False
        return True

    async def insert_one(self, collection: str, doc: dict[str, Any]) -> dict[str, Any]:
        self._validate_collection(collection)
        now = utc_now_iso()
        record = dict(doc)
        record.setdefault("id", str(uuid.uuid4()))
        record.setdefault("created_at", now)
        record["updated_at"] = now
        payload = json.dumps(record, ensure_ascii=False)

        async with self._lock:
            assert self._conn is not None
            self._conn.execute(
                f"""
                INSERT INTO {collection} (id, user_id, slug, email, category, created_at, updated_at, deleted_at, data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["id"],
                    record.get("user_id"),
                    record.get("slug"),
                    record.get("email"),
                    record.get("category"),
                    record["created_at"],
                    record["updated_at"],
                    record.get("deleted_at"),
                    payload,
                ),
            )
            self._conn.commit()
        return record

    async def find_one(self, collection: str, filters: dict[str, Any]) -> dict[str, Any] | None:
        self._validate_collection(collection)
        async with self._lock:
            assert self._conn is not None
            # Fast indexed lookup when filtering by id, email, or slug
            if "id" in filters and isinstance(filters["id"], str):
                row = self._conn.execute(f"SELECT data FROM {collection} WHERE id = ?", (filters["id"],)).fetchone()
                if not row:
                    return None
                doc = json.loads(row["data"])
                return doc if self._matches(doc, filters) else None
            if "email" in filters and isinstance(filters["email"], str):
                row = self._conn.execute(
                    f"SELECT data FROM {collection} WHERE email = ?", (filters["email"].lower(),)
                ).fetchone()
                if not row:
                    return None
                doc = json.loads(row["data"])
                return doc if self._matches(doc, filters) else None
            if "slug" in filters and isinstance(filters["slug"], str):
                rows = self._conn.execute(
                    f"SELECT data FROM {collection} WHERE slug = ?", (filters["slug"],)
                ).fetchall()
                for row in rows:
                    doc = json.loads(row["data"])
                    if self._matches(doc, filters):
                        return doc
                return None

            rows = self._conn.execute(f"SELECT data FROM {collection}").fetchall()
            for row in rows:
                doc = json.loads(row["data"])
                if self._matches(doc, filters):
                    return doc
        return None

    async def find_many(
        self,
        collection: str,
        filters: dict[str, Any] | None = None,
        *,
        sort_by: str | None = "created_at",
        descending: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        self._validate_collection(collection)
        async with self._lock:
            assert self._conn is not None
            where_clauses: list[str] = []
            params: list[Any] = []
            if filters:
                for col in ("user_id", "slug", "email", "category"):
                    if col in filters and isinstance(filters[col], str):
                        where_clauses.append(f"{col} = ?")
                        params.append(filters[col])
            sql = f"SELECT data FROM {collection}"
            if where_clauses:
                sql += " WHERE " + " AND ".join(where_clauses)
            rows = self._conn.execute(sql, params).fetchall()

        results = []
        for row in rows:
            doc = json.loads(row["data"])
            if self._matches(doc, filters):
                results.append(doc)
        if sort_by:
            results.sort(key=lambda d: str(d.get(sort_by) or ""), reverse=descending)
        return results[offset : offset + limit]

    async def update_one(
        self,
        collection: str,
        filters: dict[str, Any],
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        existing = await self.find_one(collection, filters)
        if not existing:
            return None
        merged = {**existing, **updates, "id": existing["id"], "updated_at": utc_now_iso()}
        payload = json.dumps(merged, ensure_ascii=False)
        async with self._lock:
            assert self._conn is not None
            self._conn.execute(
                f"""
                UPDATE {collection}
                SET user_id = ?, slug = ?, email = ?, category = ?, updated_at = ?, deleted_at = ?, data = ?
                WHERE id = ?
                """,
                (
                    merged.get("user_id"),
                    merged.get("slug"),
                    merged.get("email"),
                    merged.get("category"),
                    merged["updated_at"],
                    merged.get("deleted_at"),
                    payload,
                    merged["id"],
                ),
            )
            self._conn.commit()
        return merged

    async def delete_one(self, collection: str, filters: dict[str, Any]) -> bool:
        existing = await self.find_one(collection, filters)
        if not existing:
            return False
        async with self._lock:
            assert self._conn is not None
            self._conn.execute(f"DELETE FROM {collection} WHERE id = ?", (existing["id"],))
            self._conn.commit()
        return True

    async def count(self, collection: str, filters: dict[str, Any] | None = None) -> int:
        docs = await self.find_many(collection, filters, sort_by=None, limit=100000)
        return len(docs)

    async def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        return await self.find_one("users", {"id": user_id})

    async def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        return await self.find_one("users", {"email": email.strip().lower()})

    async def get_admin_by_id(self, admin_id: str) -> dict[str, Any] | None:
        return await self.find_one("admin_users", {"id": admin_id})

    async def get_admin_by_email(self, email: str) -> dict[str, Any] | None:
        return await self.find_one("admin_users", {"email": email.strip().lower()})
