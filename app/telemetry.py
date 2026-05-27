from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class MetricsSnapshot:
    total_requests: int
    total_errors: int
    cache_hits: int
    cache_misses: int


class AppMetrics:
    """Thread-safe counters for lightweight local observability."""

    def __init__(self) -> None:
        self._lock = Lock()
        self._total_requests = 0
        self._total_errors = 0
        self._cache_hits = 0
        self._cache_misses = 0

    def record_request(self, status_code: int) -> None:
        with self._lock:
            self._total_requests += 1
            if status_code >= 500:
                self._total_errors += 1

    def record_cache_hit(self) -> None:
        with self._lock:
            self._cache_hits += 1

    def record_cache_miss(self) -> None:
        with self._lock:
            self._cache_misses += 1

    def snapshot(self) -> MetricsSnapshot:
        with self._lock:
            return MetricsSnapshot(
                total_requests=self._total_requests,
                total_errors=self._total_errors,
                cache_hits=self._cache_hits,
                cache_misses=self._cache_misses,
            )
