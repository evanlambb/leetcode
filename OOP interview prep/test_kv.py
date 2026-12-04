"""Tests for the in-memory KV store (kv.py).

Standard-library unittest only, per the drill spec. A controllable clock makes
every TTL assertion deterministic — no sleep() anywhere.

Run from this folder:
    python -m unittest test_kv -v
"""

import importlib.util
import pathlib
import unittest


# kv.py lives in a folder whose name contains spaces, so load it by path
# rather than relying on a package import.
_KV_PATH = pathlib.Path(__file__).with_name("kv.py")
_spec = importlib.util.spec_from_file_location("kv", _KV_PATH)
kv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kv)

KVStore = kv.KVStore
TransactionError = kv.TransactionError


class FakeClock:
    """A manually advanced clock returning milliseconds."""

    def __init__(self, start: int = 0) -> None:
        self.t = start

    def __call__(self) -> int:
        return self.t

    def advance(self, ms: int) -> None:
        self.t += ms


class BaseKVTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FakeClock(start=1000)
        self.s = KVStore(clock=self.clock)


# ---------------------------------------------------------------------------
# Basic CRUD, no transactions
# ---------------------------------------------------------------------------
class TestBasicOps(BaseKVTest):
    def test_get_missing_returns_none(self):
        self.assertIsNone(self.s.get("nope"))

    def test_set_then_get(self):
        self.s.set("a", 1)
        self.assertEqual(self.s.get("a"), 1)

    def test_overwrite_replaces_value(self):
        self.s.set("a", 1)
        self.s.set("a", 2)
        self.assertEqual(self.s.get("a"), 2)

    def test_delete_existing_returns_true(self):
        self.s.set("a", 1)
        self.assertTrue(self.s.delete("a"))
        self.assertIsNone(self.s.get("a"))

    def test_delete_missing_returns_false(self):
        self.assertFalse(self.s.delete("ghost"))

    def test_value_can_be_falsy(self):
        # 0, "", None, [] are valid stored values and must not read as "absent".
        for val in (0, "", [], False):
            self.s.set("k", val)
            self.assertEqual(self.s.get("k"), val)

    def test_store_none_as_value(self):
        # Storing None is indistinguishable from "missing" through get(), which
        # is an accepted limitation of a None-sentinel API. Delete still proves
        # the key existed.
        self.s.set("k", None)
        self.assertTrue(self.s.delete("k"))


# ---------------------------------------------------------------------------
# Single (non-nested) transactions
# ---------------------------------------------------------------------------
class TestSingleTransaction(BaseKVTest):
    def test_read_your_own_write(self):
        self.s.set("k", "v0")
        self.s.begin()
        self.s.set("k", "v1")
        self.assertEqual(self.s.get("k"), "v1")

    def test_commit_persists(self):
        self.s.set("k", "v0")
        self.s.begin()
        self.s.set("k", "v1")
        self.s.commit()
        self.assertEqual(self.s.get("k"), "v1")

    def test_rollback_discards(self):
        self.s.set("k", "v0")
        self.s.begin()
        self.s.set("k", "v1")
        self.s.rollback()
        self.assertEqual(self.s.get("k"), "v0")

    def test_rollback_of_new_key_leaves_it_absent(self):
        self.s.begin()
        self.s.set("fresh", 1)
        self.s.rollback()
        self.assertIsNone(self.s.get("fresh"))

    def test_staged_delete_hides_committed_value(self):
        self.s.set("k", "v")
        self.s.begin()
        self.assertTrue(self.s.delete("k"))
        self.assertIsNone(self.s.get("k"))

    def test_staged_delete_rolled_back_restores_value(self):
        self.s.set("k", "v")
        self.s.begin()
        self.s.delete("k")
        self.s.rollback()
        self.assertEqual(self.s.get("k"), "v")

    def test_staged_delete_committed_removes_value(self):
        self.s.set("k", "v")
        self.s.begin()
        self.s.delete("k")
        self.s.commit()
        self.assertIsNone(self.s.get("k"))

    def test_delete_missing_in_txn_returns_false(self):
        self.s.begin()
        self.assertFalse(self.s.delete("ghost"))

    def test_set_then_delete_then_set_in_same_txn(self):
        self.s.begin()
        self.s.set("k", 1)
        self.assertTrue(self.s.delete("k"))
        self.s.set("k", 2)
        self.s.commit()
        self.assertEqual(self.s.get("k"), 2)


# ---------------------------------------------------------------------------
# Empty commit / empty rollback and no-transaction errors
# ---------------------------------------------------------------------------
class TestEmptyAndErrors(BaseKVTest):
    def test_commit_with_no_transaction_raises(self):
        with self.assertRaises(TransactionError):
            self.s.commit()

    def test_rollback_with_no_transaction_raises(self):
        with self.assertRaises(TransactionError):
            self.s.rollback()

    def test_commit_empty_transaction_is_noop(self):
        self.s.set("k", "v")
        self.s.begin()
        self.s.commit()  # nothing staged
        self.assertEqual(self.s.get("k"), "v")
        # And we are back to no active transaction.
        with self.assertRaises(TransactionError):
            self.s.commit()

    def test_rollback_empty_transaction_is_noop(self):
        self.s.set("k", "v")
        self.s.begin()
        self.s.rollback()  # nothing staged
        self.assertEqual(self.s.get("k"), "v")
        with self.assertRaises(TransactionError):
            self.s.rollback()

    def test_commit_then_commit_second_raises(self):
        self.s.begin()
        self.s.commit()
        with self.assertRaises(TransactionError):
            self.s.commit()


# ---------------------------------------------------------------------------
# Nested transactions
# ---------------------------------------------------------------------------
class TestNestedTransactions(BaseKVTest):
    def test_inner_rollback_keeps_outer(self):
        self.s.set("k", "v0")
        self.s.begin()
        self.s.set("k", "v1")
        self.s.begin()
        self.s.set("k", "v2")
        self.assertEqual(self.s.get("k"), "v2")
        self.s.rollback()  # drop inner
        self.assertEqual(self.s.get("k"), "v1")
        self.s.commit()  # persist outer
        self.assertEqual(self.s.get("k"), "v1")

    def test_inner_commit_merges_into_outer_not_store(self):
        self.s.set("k", "v0")
        self.s.begin()
        self.s.begin()
        self.s.set("k", "v2")
        self.s.commit()  # inner -> outer only
        # Outer still open: store must be untouched, outer view shows v2.
        self.assertEqual(self.s.get("k"), "v2")
        self.s.rollback()  # drop outer -> inner's change vanishes too
        self.assertEqual(self.s.get("k"), "v0")

    def test_full_nested_commit_chain_persists(self):
        self.s.begin()
        self.s.set("a", 1)
        self.s.begin()
        self.s.set("b", 2)
        self.s.begin()
        self.s.set("c", 3)
        self.s.commit()
        self.s.commit()
        self.s.commit()
        self.assertEqual(self.s.get("a"), 1)
        self.assertEqual(self.s.get("b"), 2)
        self.assertEqual(self.s.get("c"), 3)

    def test_nested_delete_merges_outward(self):
        self.s.set("a", 1)
        self.s.begin()
        self.s.begin()
        self.s.delete("a")
        self.assertIsNone(self.s.get("a"))
        self.s.commit()  # delete sentinel -> outer
        self.assertIsNone(self.s.get("a"))
        self.s.commit()  # delete applied to store
        self.assertIsNone(self.s.get("a"))

    def test_inner_overrides_then_rolls_back_to_outer_write(self):
        self.s.begin()
        self.s.set("k", "outer")
        self.s.begin()
        self.s.set("k", "inner")
        self.s.rollback()
        self.assertEqual(self.s.get("k"), "outer")
        self.s.commit()
        self.assertEqual(self.s.get("k"), "outer")

    def test_deep_nesting_independent_keys(self):
        depth = 20
        for i in range(depth):
            self.s.begin()
            self.s.set(f"k{i}", i)
        for _ in range(depth):
            self.s.commit()
        for i in range(depth):
            self.assertEqual(self.s.get(f"k{i}"), i)

    def test_outer_rollback_discards_all_inner_commits(self):
        self.s.begin()
        self.s.begin()
        self.s.set("x", 1)
        self.s.commit()  # into outer
        self.s.begin()
        self.s.set("y", 2)
        self.s.commit()  # into outer
        self.s.rollback()  # drop outer entirely
        self.assertIsNone(self.s.get("x"))
        self.assertIsNone(self.s.get("y"))


# ---------------------------------------------------------------------------
# TTL / expiry (lazy, set-time deadline)
# ---------------------------------------------------------------------------
class TestExpiry(BaseKVTest):
    def test_value_present_before_expiry(self):
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(99)
        self.assertEqual(self.s.get("k"), "v")

    def test_value_gone_at_expiry_boundary(self):
        # expire_at uses now >= expire_at, so exactly at the deadline it's gone.
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(100)
        self.assertIsNone(self.s.get("k"))

    def test_value_gone_after_expiry(self):
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(1000)
        self.assertIsNone(self.s.get("k"))

    def test_no_ttl_never_expires(self):
        self.s.set("k", "v")
        self.clock.advance(10 ** 9)
        self.assertEqual(self.s.get("k"), "v")

    def test_overwrite_without_ttl_clears_expiry(self):
        self.s.set("k", "a", ttl_ms=50)
        self.s.set("k", "b")  # no ttl -> no expiry
        self.clock.advance(10_000)
        self.assertEqual(self.s.get("k"), "b")

    def test_overwrite_with_new_ttl_resets_deadline(self):
        self.s.set("k", "a", ttl_ms=50)
        self.clock.advance(40)
        self.s.set("k", "b", ttl_ms=50)  # new 50ms window from now
        self.clock.advance(40)  # 80 total, but only 40 since reset
        self.assertEqual(self.s.get("k"), "b")
        self.clock.advance(10)  # now 50 since reset
        self.assertIsNone(self.s.get("k"))

    def test_delete_expired_key_returns_false(self):
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(100)
        self.assertFalse(self.s.delete("k"))

    def test_expire_at_fixed_at_set_time_across_commit(self):
        # Deadline is frozen when set() runs, even if the value sits staged in a
        # transaction past that deadline before commit.
        self.s.begin()
        self.s.set("k", "v", ttl_ms=100)  # deadline = now + 100
        self.clock.advance(200)
        self.s.commit()
        self.assertIsNone(self.s.get("k"))

    def test_staged_entry_readable_before_its_deadline(self):
        self.s.begin()
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(50)
        self.assertEqual(self.s.get("k"), "v")
        self.s.commit()
        self.assertEqual(self.s.get("k"), "v")

    def test_purge_on_read_removes_from_store(self):
        # After an expired committed key is read, it should be physically gone.
        self.s.set("k", "v", ttl_ms=100)
        self.clock.advance(100)
        self.assertIsNone(self.s.get("k"))
        self.assertNotIn("k", self.s._store)  # purge-on-read, store only


if __name__ == "__main__":
    unittest.main(verbosity=2)
