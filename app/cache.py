import time
from collections.abc import Hashable
from dataclasses import dataclass
from typing import Generic, TypeVar

ValueT = TypeVar("ValueT")


@dataclass(frozen=True)
class CacheEntry(Generic[ValueT]):
    value: ValueT
    expires_at: float


class TTLCache(Generic[ValueT]):
    """Small in-process TTL cache for local demos and single-node deployments."""

    def __init__(self, ttl_seconds: int, max_entries: int) -> None:
        self._ttl_seconds = ttl_seconds
        self._max_entries = max_entries
        self._entries: dict[Hashable, CacheEntry[ValueT]] = {}

    def get(self, key: Hashable) -> ValueT | None:
        entry = self._entries.get(key)
        if entry is None:
            return None

        if entry.expires_at <= time.monotonic():
            self._entries.pop(key, None)
            return None

        return entry.value

    def set(self, key: Hashable, value: ValueT) -> None:
        self._evict_expired()
        if len(self._entries) >= self._max_entries:
            oldest_key = min(self._entries, key=lambda item: self._entries[item].expires_at)
            self._entries.pop(oldest_key, None)

        self._entries[key] = CacheEntry(
            value=value,
            expires_at=time.monotonic() + self._ttl_seconds,
        )

    def snapshot(self) -> dict[str, int]:
        self._evict_expired()
        return {
            "entries": len(self._entries),
            "max_entries": self._max_entries,
            "ttl_seconds": self._ttl_seconds,
        }

    def _evict_expired(self) -> None:
        now = time.monotonic()
        expired_keys = [key for key, entry in self._entries.items() if entry.expires_at <= now]
        for key in expired_keys:
            self._entries.pop(key, None)
