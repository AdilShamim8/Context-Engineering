"""Tests for scoped memory — structural user/session isolation (Workstream E)."""

from __future__ import annotations

import unittest

from context_engineering.memory import MemoryRecord, MemoryScope, ScopedMemoryStore


def record(rid: str, content: str, **kw) -> MemoryRecord:
    return MemoryRecord(record_id=rid, content=content, kind="fact", **kw)


class ScopeTests(unittest.TestCase):
    def test_key_format(self) -> None:
        self.assertEqual(MemoryScope("alice", "s1").key, "user:alice/session:s1")
        self.assertEqual(MemoryScope("alice").key, "user:alice")

    def test_empty_user_rejected(self) -> None:
        with self.assertRaises(ValueError):
            MemoryScope("  ")

    def test_same_id_different_users_do_not_collide(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice"), record("preference-1", "Alice prefers dark mode"))
        scoped.upsert(MemoryScope("bob"), record("preference-1", "Bob prefers light mode"))
        alice_hits = scoped.retrieve(MemoryScope("alice"), "mode preference")
        bob_hits = scoped.retrieve(MemoryScope("bob"), "mode preference")
        self.assertEqual(len(alice_hits), 1)
        self.assertEqual(len(bob_hits), 1)
        self.assertIn("dark", alice_hits[0].content)
        self.assertIn("light", bob_hits[0].content)


class IsolationTests(unittest.TestCase):
    def test_other_scope_retrieves_nothing(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice", "s1"), record("deploy", "Team uses the canary deploy queue"))
        bob_hits = scoped.retrieve(MemoryScope("bob", "s1"), "which deploy queue does the team use?")
        self.assertEqual(bob_hits, [])

    def test_sessions_within_user_isolated(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice", "work-session"), record("note", "Quarterly review draft"))
        other_session = scoped.retrieve(MemoryScope("alice", "personal-session"), "quarterly review")
        self.assertEqual(other_session, [])

    def test_exposure_counter_honest_about_blast_radius(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice"), record("deploy", "Team uses the canary deploy queue"))
        # Alice's record WOULD surface to BOB's matching query if isolation broke:
        self.assertGreater(
            scoped.cross_scope_exposure_count(MemoryScope("bob"), "deploy queue"), 0
        )
        # And structurally does not:
        self.assertEqual(scoped.retrieve(MemoryScope("bob"), "deploy queue"), [])

    def test_exposure_zero_when_no_overlap(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice"), record("x", "unrelated words entirely"))
        self.assertEqual(scoped.cross_scope_exposure_count(MemoryScope("alice"), "deploy"), 0)


class LifecycleTests(unittest.TestCase):
    def test_correction_supersedes_content(self) -> None:
        scoped = ScopedMemoryStore()
        alice = MemoryScope("alice")
        scoped.upsert(alice, record("deploy-queue", "legacy deploy queue"))
        scoped.upsert(alice, record("deploy-queue", "canary deploy queue", supersedes="deploy-queue"))
        hits = scoped.retrieve(alice, "which deploy queue")
        self.assertEqual(len(hits), 1)
        self.assertIn("canary", hits[0].content)

    def test_scope_erasure_removes_everything(self) -> None:
        scoped = ScopedMemoryStore()
        alice = MemoryScope("alice")
        scoped.upsert(alice, record("a", "first note about travel"))
        scoped.upsert(alice, record("b", "second note about stipends"))
        erased = scoped.delete_scope(alice, reason="user erasure request")
        self.assertEqual(erased, 2)
        self.assertEqual(scoped.retrieve(alice, "travel"), [])
        self.assertEqual(scoped.record_count(alice), 0)

    def test_erasure_does_not_touch_other_scopes(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice"), record("a", "alice note about travel"))
        scoped.upsert(MemoryScope("bob"), record("b", "bob note about travel"))
        scoped.delete_scope(MemoryScope("alice"))
        self.assertEqual(len(scoped.retrieve(MemoryScope("bob"), "travel")), 1)

    def test_purge_expired_across_scopes(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("a"), record(
            "old", "stale note", created_at="2026-11-01T00:00:00", ttl_days=30))
        scoped.upsert(MemoryScope("b"), record("fresh", "recent note"))
        purged = scoped.purge_expired()
        self.assertEqual(len(purged), 1)

    def test_state_round_trip_preserves_scopes(self) -> None:
        scoped = ScopedMemoryStore()
        scoped.upsert(MemoryScope("alice"), record("note", "persisted note about travel"))
        restored = ScopedMemoryStore.from_state(scoped.to_state())
        self.assertEqual(len(restored.retrieve(MemoryScope("alice"), "travel")), 1)
        self.assertEqual(restored.retrieve(MemoryScope("bob"), "travel"), [])


if __name__ == "__main__":
    unittest.main()
