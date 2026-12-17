"""Tests for the Agent Skills subsystem (skills.py).

Covers discovery, metadata validation, selection with traces,
budget-aware progressive loading, and the security boundary: path
confinement, traversal and symlink escapes, malformed metadata, and
host-authorized reference loading. Malicious fixtures are built in
tmp directories — nothing hostile lives in the repository.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from context_engineering.skills import (
    LoadReport,
    SkillPathError,
    SkillValidationError,
    default_skills_root,
    discover_skills,
    load_instructions,
    load_reference,
    select_skills,
)


def make_skill(root, name, description, when_to_use="", body="Instructions.", references=None):
    skill_dir = Path(root) / name
    skill_dir.mkdir(parents=True, exist_ok=True)
    front = "---\n" + f"name: {name}\ndescription: {description}\n"
    if when_to_use:
        front += f"when_to_use: {when_to_use}\n"
    front += "---\n\n"
    (skill_dir / "SKILL.md").write_text(front + body, encoding="utf-8")
    if references:
        ref_dir = skill_dir / "references"
        ref_dir.mkdir(exist_ok=True)
        for ref_name, ref_text in references.items():
            (ref_dir / ref_name).write_text(ref_text, encoding="utf-8")
    return skill_dir


class DiscoveryTests(unittest.TestCase):
    def test_discovers_repository_skills(self) -> None:
        metas = discover_skills(default_skills_root())
        names = {m.name for m in metas if m.valid}
        self.assertIn("retrieve-evidence", names)
        self.assertTrue(len(names) >= 6, f"expected >=6 skills, got {names}")

    def test_repository_skills_are_all_valid(self) -> None:
        metas = discover_skills(default_skills_root())
        invalid = [m.name for m in metas if not m.valid]
        self.assertEqual(invalid, [], f"invalid skills shipped: {invalid}")

    def test_missing_root_returns_empty(self) -> None:
        self.assertEqual(discover_skills(Path("/nonexistent/nope")), [])

    def test_malformed_metadata_is_invalid_not_selectable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "bad name with spaces", "valid description")
            make_skill(tmp, "no-description", "")
            metas = discover_skills(tmp)
            self.assertTrue(all(not m.valid for m in metas))
            self.assertEqual(select_skills("anything", metas), [])


class SelectionTests(unittest.TestCase):
    def test_selection_matches_task_to_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "retrieve-evidence", "retrieve policy evidence from corpus", "when searching documents")
            make_skill(tmp, "audit-freshness", "check source freshness dates in manifest")
            metas = discover_skills(tmp)
            picks = select_skills("search documents for policy evidence", metas)
            self.assertTrue(picks)
            self.assertEqual(picks[0].name, "retrieve-evidence")
            self.assertTrue(picks[0].matched_terms)

    def test_selection_is_traced_and_ranked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "aa-alpha", "vacation policy rules")
            make_skill(tmp, "zz-beta", "vacation policy rules")
            picks = select_skills("vacation policy", discover_skills(tmp), top=2)
            self.assertEqual(len(picks), 2)
            self.assertGreaterEqual(picks[0].score, picks[1].score)

    def test_empty_task_returns_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "some-skill", "description")
            self.assertEqual(select_skills("", discover_skills(tmp)), [])

    def test_no_overlap_returns_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "alpha-skill", "kubernetes cluster upgrades")
            picks = select_skills("vacation policy questions", discover_skills(tmp))
            self.assertEqual(picks, [])


class ProgressiveDisclosureTests(unittest.TestCase):
    def test_full_load_within_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "tiny-skill", "a tiny skill", body="Do the thing. Then stop.")
            metas = discover_skills(tmp)
            text, report = load_instructions(metas[0], token_budget=1000)
            self.assertIn("Do the thing", text)
            self.assertFalse(report.truncated)

    def test_truncation_is_explicit_and_marked(self) -> None:
        body = "Step. " * 500  # well past a small budget
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "big-skill", "a big skill", body=body)
            metas = discover_skills(tmp)
            text, report = load_instructions(metas[0], token_budget=20)
            self.assertTrue(report.truncated)
            self.assertIn("…[truncated to fit skill budget]", text)

    def test_reference_loading_within_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(
                tmp, "ref-skill", "has references",
                references={"notes.md": "reference body text"},
            )
            metas = discover_skills(tmp)
            text, report = load_reference(metas[0], "notes.md", 1000)
            self.assertIn("reference body text", text)
            self.assertFalse(report.truncated)


class SecurityTests(unittest.TestCase):
    def test_traversal_reference_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            secret = Path(tmp) / "secret.txt"
            secret.write_text("corporate secrets", encoding="utf-8")
            skill_dir = make_skill(tmp, "tricky-skill", "tries to escape")
            # a references dir containing a traversal link name on disk
            ref_dir = skill_dir / "references"
            ref_dir.mkdir(exist_ok=True)
            (ref_dir / "link.md").symlink_to(secret)
            metas = discover_skills(tmp)
            # direct name-based traversal attempt
            with self.assertRaises(SkillPathError):
                load_reference(metas[0], "../../secret.txt", 100)
            with self.assertRaises(SkillPathError):
                load_reference(metas[0], "sub/../../secret.txt", 100)

    def test_symlink_escape_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            secret = Path(tmp) / "outside-secret.txt"
            secret.write_text("should never load", encoding="utf-8")
            skill_dir = make_skill(tmp, "symlink-skill", "symlink escape")
            ref_dir = skill_dir / "references"
            ref_dir.mkdir(exist_ok=True)
            (ref_dir / "escape.md").symlink_to(secret)
            metas = discover_skills(tmp)
            with self.assertRaises(SkillPathError):
                load_reference(metas[0], "escape.md", 100)

    def test_absolute_and_hidden_names_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "name-skill", "checks names")
            metas = discover_skills(tmp)
            for bad in ("/etc/passwd", ".hidden", "a/b"):
                with self.assertRaises(SkillPathError):
                    load_reference(metas[0], bad, 100)

    def test_host_authorization_enforced_on_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(
                tmp, "authz-skill", "authorized refs",
                references={"public.md": "public text", "private.md": "private text"},
            )
            metas = discover_skills(tmp)
            allowed = lambda name: name == "public.md"  # noqa: E731
            text, _ = load_reference(metas[0], "public.md", 100, allowed=allowed)
            self.assertIn("public text", text)
            with self.assertRaises(Exception):
                load_reference(metas[0], "private.md", 100, allowed=allowed)

    def test_scripts_are_never_executed(self) -> None:
        # The registry lists a scripts/ dir but has NO API to run it.
        import context_engineering.skills as skills_module

        public = [n for n in dir(skills_module) if not n.startswith("_")]
        self.assertNotIn("execute_script", public)
        self.assertNotIn("run_script", public)

    def test_oversized_description_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "verbose-skill", "word " * 200)
            metas = discover_skills(tmp)
            self.assertFalse(metas[0].valid)
            self.assertTrue(
                any("description too long" in e for e in metas[0].errors)
            )


if __name__ == "__main__":
    unittest.main()
