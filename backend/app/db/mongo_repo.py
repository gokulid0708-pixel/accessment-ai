"""MongoDB Atlas / self-hosted async repository (via motor)."""

from __future__ import annotations

import uuid
from typing import Any

from app.db.repository import COLLECTIONS
from app.security import utc_now_iso


class MongoRepository:
    mode = "mongodb"

    def __init__(self, uri: str, db_name: str) -> None:
        self.uri = uri
        self.db_name = db_name
        self._client: Any = None
        self._db: Any = None

    async def initialize(self) -> None:
        try:
            from motor.motor_asyncio import AsyncIOMotorClient  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "DATABASE_MODE=mongodb requires the 'motor' package. "
                "Install it with: pip install -r requirements-optional.txt"
            ) from exc

        self._client = AsyncIOMotorClient(self.uri, serverSelectionTimeoutMS=5000)
        self._db = self._client[self.db_name]
        # Verify connectivity honestly
        await self._client.admin.command("ping")
        await self._create_indexes()

    async def _create_indexes(self) -> None:
        await self._db["users"].create_index("email", unique=True)
        await self._db["admin_users"].create_index("email", unique=True)
        await self._db["services"].create_index("slug", unique=True)
        await self._db["services"].create_index("category")
        await self._db["accessibility_profiles"].create_index("user_id", unique=True)
        for coll in ("form_drafts", "applications", "documents", "conversations", "notifications", "support_requests"):
            await self._db[coll].create_index("user_id")
            await self._db[coll].create_index("created_at")
        await self._db["messages"].create_index("conversation_id")
        await self._db["audit_logs"].create_index("created_at")
        await self._db["knowledge_documents"].create_index("service_slug")

    async def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None

    async def ping(self) -> bool:
        if not self._client:
            return False
        try:
            await self._client.admin.command("ping")
            return True
        except Exception:
            return False

    def _clean(self, doc: dict[str, Any] | None) -> dict[str, Any] | None:
        if doc is None:
            return None
        d = dict(doc)
        d.pop("_id", None)
        return d

    def _validate(self, collection: str) -> None:
        if collection not in COLLECTIONS:
            raise ValueError(f"Unknown collection: {collection}")

    async def insert_one(self, collection: str, doc: dict[str, Any]) -> dict[str, Any]:
        self._validate(collection)
        now = utc_now_iso()
        record = dict(doc)
        record.setdefault("id", str(uuid.uuid4()))
        record.setdefault("created_at", now)
        record["updated_at"] = now
        await self._db[collection].insert_one(dict(record))
        return record

    async def find_one(self, collection: str, filters: dict[str, Any]) -> dict[str, Any] | None:
        self._validate(collection)
        doc = await self._db[collection].find_one(filters)
        return self._clean(doc)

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
        self._validate(collection)
        cursor = self._db[collection].find(filters or {})
        if sort_by:
            cursor = cursor.sort(sort_by, -1 if descending else 1)
        cursor = cursor.skip(offset).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [self._clean(d) for d in docs if d is not None]

    async def update_one(
        self,
        collection: str,
        filters: dict[str, Any],
        updates: dict[str, Any],
    ) -> dict[str, Any] | None:
        self._validate(collection)
        clean_updates = {k: v for k, v in updates.items() if k not in {"_id", "id"}}
        clean_updates["updated_at"] = utc_now_iso()
        result = await self._db[collection].find_one_and_update(
            filters,
            {"$set": clean_updates},
            return_document=True,
        )
        return self._clean(result)

    async def delete_one(self, collection: str, filters: dict[str, Any]) -> bool:
        self._validate(collection)
        res = await self._db[collection].delete_one(filters)
        return bool(res.deleted_count)

    async def count(self, collection: str, filters: dict[str, Any] | None = None) -> int:
        self._validate(collection)
        return int(await self._db[collection].count_documents(filters or {}))

    async def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        return await self.find_one("users", {"id": user_id})

    async def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        return await self.find_one("users", {"email": email.strip().lower()})

    async def get_admin_by_id(self, admin_id: str) -> dict[str, Any] | None:
        return await self.find_one("admin_users", {"id": admin_id})

    async def get_admin_by_email(self, email: str) -> dict[str, Any] | None:
        return await self.find_one("admin_users", {"email": email.strip().lower()})
