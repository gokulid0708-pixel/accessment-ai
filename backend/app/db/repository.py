"""Generic async repository interface for all 17+ ACCESSMATE AI collections."""

from __future__ import annotations

from typing import Any, Protocol


class DataRepository(Protocol):
    mode: str

    async def initialize(self) -> None: ...
    async def close(self) -> None: ...
    async def ping(self) -> bool: ...

    # Generic CRUD over named collections
    async def insert_one(self, collection: str, doc: dict[str, Any]) -> dict[str, Any]: ...
    async def find_one(self, collection: str, filters: dict[str, Any]) -> dict[str, Any] | None: ...
    async def find_many(
        self,
        collection: str,
        filters: dict[str, Any] | None = None,
        *,
        sort_by: str | None = None,
        descending: bool = True,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]: ...
    async def update_one(
        self,
        collection: str,
        filters: dict[str, Any],
        updates: dict[str, Any],
    ) -> dict[str, Any] | None: ...
    async def delete_one(self, collection: str, filters: dict[str, Any]) -> bool: ...
    async def count(self, collection: str, filters: dict[str, Any] | None = None) -> int: ...

    # Convenience helpers used by auth & middleware
    async def get_user_by_id(self, user_id: str) -> dict[str, Any] | None: ...
    async def get_user_by_email(self, email: str) -> dict[str, Any] | None: ...
    async def get_admin_by_id(self, admin_id: str) -> dict[str, Any] | None: ...
    async def get_admin_by_email(self, email: str) -> dict[str, Any] | None: ...


COLLECTIONS = [
    "users",
    "accessibility_profiles",
    "services",
    "service_sources",
    "service_versions",
    "form_templates",
    "form_drafts",
    "applications",
    "documents",
    "conversations",
    "messages",
    "notifications",
    "feedback",
    "support_requests",
    "admin_users",
    "audit_logs",
    "knowledge_documents",
    "eligibility_results",
]
