# Drill Spec: In-Memory KV Store with TTL & Nested Transactions
# Goal: Build a clean, tested, in-memory key-value store in your primary interview language 
# (Python, TypeScript, Go, or Java) using an AI assistant iteratively—without one-shotting the solution.

# Required API

# set(key: string, value: any, ttl_ms?: number): void — Stores value under key. If ttl_ms is provided, 
# the key expires after ttl_ms milliseconds. Overwriting an existing key replaces both its value and its 
# TTL (if ttl_ms is omitted on overwrite, the key no longer expires).

# get(key: string): any | null — Returns the value if the key exists and has not expired; otherwise returns null 
# (or None/undefined per language convention).

# delete(key: string): boolean — Removes the key if it exists and is unexpired; returns true if deleted, false otherwise.

# begin(): void — Starts a new transaction. Must support nested transactions.

# commit(): void — Commits the current (innermost) transaction into its parent transaction, or into the main store if top-level. 
# Raises/returns an error if no transaction is active.

# rollback(): void — Discards all changes made in the current (innermost) transaction. Raises/returns an error if no transaction is active.

# Constraints

# Deterministic time: Accept an injectable clock function (e.g., clock = () => Date.now()) in the constructor so TTL 
# tests run instantaneously without sleep().

# No external libraries for core logic (standard library + your unit test framework only).

# Single-threaded (no concurrency/locking required unless you finish early).


import time
import time
from typing import Any, Callable, Dict, List, Optional


class TransactionError(Exception):
    """Raised when a transaction operation is invalid (e.g. commit/rollback with no active transaction)."""
    pass


# Sentinel marking a key that was deleted within a transaction overlay.
# We need this to distinguish "staged delete" from "untouched by the transaction".
_DELETED = object()


class _Entry:
    """A stored value plus its expiry metadata.

    `expire_at` is an absolute time in milliseconds (same units as the clock),
    or None for no expiry. Expiry is computed at set time and enforced lazily
    on access (expiry-on-access); a min-heap reaper for eager cleanup can be
    layered on later without changing these semantics.
    """

    __slots__ = ("value", "expire_at")

    def __init__(self, value: Any, expire_at: Optional[int] = None) -> None:
        self.value = value
        self.expire_at = expire_at

    def is_expired(self, now: int) -> bool:
        return self.expire_at is not None and now >= self.expire_at


class KVStore:
    """In-memory key-value store with TTL and nested transactions.

    Supports:
      - set / get / delete
      - nested transactions via begin / commit / rollback, implemented as a
        stack of overlays; commit merges the top overlay into the one below
        (or into the committed store at the top level), rollback discards it
      - read-your-own-writes: reads see the nearest enclosing transaction's
        uncommitted writes; rollback discards them
      - per-key TTL: expire_at is computed at set time (clock() + ttl_ms) and
        enforced lazily on access. Expired committed entries are purged on read.

    Not yet implemented:
      - eager reaping (a min-heap sweep of expired keys); expiry is lazy only.
    """

    def __init__(self, clock: Optional[Callable[[], int]] = None) -> None:
        """Create an empty store.

        Args:
            clock: Injectable time source returning the current time in
                milliseconds. Lets TTL tests run deterministically without
                sleeping. Defaults to wall-clock time when not provided.
        """
        self._clock: Callable[[], int] = clock or (lambda: int(time.time() * 1000))
        # Committed state.
        self._store: Dict[str, _Entry] = {}
        # Stack of transaction overlays, innermost (most recent begin) last.
        # Each overlay maps key -> _Entry (staged write) or _DELETED (staged
        # deletion). Empty list means no transaction is active.
        self._overlays: List[Dict[str, Any]] = []

    def _in_transaction(self) -> bool:
        return len(self._overlays) > 0

    def _resolve(self, key: str) -> Optional[_Entry]:
        """Return the effective _Entry for `key` in the current view, or None.

        Walks overlays innermost -> outermost; the first overlay that mentions
        the key decides (a _DELETED sentinel resolves to None). Falls through to
        the committed store, where an expired entry is purged and treated as
        absent.
        """
        for overlay in reversed(self._overlays):
            if key in overlay:
                staged = overlay[key]
                if staged is _DELETED:
                    return None
                return staged
        entry = self._store.get(key)
        if entry is None:
            return None
        if entry.is_expired(self._clock()):
            # Purge-on-read, limited to the committed store.
            del self._store[key]
            return None
        return entry

    def set(self, key: str, value: Any, ttl_ms: Optional[int] = None) -> None:
        """Store `value` under `key`.

        If a transaction is active, the write is staged in the innermost
        transaction and only applied outward on commit.

        Args:
            key: Key to store under.
            value: Value to associate with the key.
            ttl_ms: Optional time-to-live in milliseconds. When provided, the
                key expires at clock() + ttl_ms (computed now, at set time).
                When omitted, the key has no expiry; overwriting an existing
                key without ttl_ms therefore clears any prior TTL.
        """
        expire_at = self._clock() + ttl_ms if ttl_ms is not None else None
        entry = _Entry(value, expire_at)
        if self._in_transaction():
            self._overlays[-1][key] = entry
        else:
            self._store[key] = entry

    def get(self, key: str) -> Optional[Any]:
        """Return the value for `key`, or None if absent or expired.

        Reads honor the nearest enclosing transaction's uncommitted writes.
        """
        entry = self._resolve(key)
        return entry.value if entry is not None else None

    def delete(self, key: str) -> bool:
        """Remove `key`.

        If a transaction is active, the deletion is staged in the innermost
        transaction.

        Returns:
            True if the key existed (unexpired) in the current view and was
            removed, False otherwise.
        """
        existed = self._resolve(key) is not None
        if self._in_transaction():
            self._overlays[-1][key] = _DELETED
            return existed
        if existed:
            # _resolve already purged an expired entry, so a live key is all
            # that remains to remove here.
            self._store.pop(key, None)
            return True
        return False

    def begin(self) -> None:
        """Start a transaction, nested inside any currently active one."""
        self._overlays.append({})

    def commit(self) -> None:
        """Merge the innermost transaction one level outward.

        Its staged changes are applied to the enclosing transaction, or to the
        committed store when it is the outermost transaction.

        Raises:
            TransactionError: If no transaction is active.
        """
        if not self._in_transaction():
            raise TransactionError("no active transaction to commit")
        top = self._overlays.pop()
        if self._overlays:
            # Merge into the now-innermost overlay, preserving _DELETED markers.
            self._overlays[-1].update(top)
        else:
            for key, staged in top.items():
                if staged is _DELETED:
                    self._store.pop(key, None)
                else:
                    self._store[key] = staged

    def rollback(self) -> None:
        """Discard the innermost transaction's staged changes.

        Raises:
            TransactionError: If no transaction is active.
        """
        if not self._in_transaction():
            raise TransactionError("no active transaction to roll back")
        self._overlays.pop()
