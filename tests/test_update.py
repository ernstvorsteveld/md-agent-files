"""Tests for the update-agents CLI."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import re
import tempfile
import unittest

from init_agents import __version__
from init_agents.update import main, merge_agents_with_extras, update_agents_file

REPO_ROOT = Path(__file__).resolve().parent.parent


def _read_expected_version() -> str:
    content = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', content, re.MULTILINE)
    assert match is not None, "Could not find version in pyproject.toml"
    return match.group(1)


class UpdateAgentsCliTest(unittest.TestCase):
    def test_recreates_agents_md_with_extras_and_is_idempotent(self) -> None:
        base_content = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        extra_line = "@[Java 27 & Gradle Rules](.agents/rules/java-gradle.md)"

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "AGENTS.md").write_text("stale content\n", encoding="utf-8")
            (target / "extras.md").write_text(f"{extra_line}\n", encoding="utf-8")

            dest, added, extras_found = update_agents_file(target)
            first_result = dest.read_text(encoding="utf-8")

            self.assertEqual(dest, target.resolve() / "AGENTS.md")
            self.assertTrue(extras_found)
            self.assertEqual(added, 1)
            self.assertEqual(
                first_result,
                base_content.rstrip("\n") + "\n" + extra_line + "\n",
            )

            # Running repeatedly must produce byte-for-byte identical output
            dest2, added2, extras_found2 = update_agents_file(target)
            second_result = dest2.read_text(encoding="utf-8")

            self.assertTrue(extras_found2)
            self.assertEqual(added2, 1)
            self.assertEqual(second_result, first_result)
            self.assertEqual(second_result.count(extra_line), 1)

    def test_skips_lines_already_in_agents_md_and_duplicates_in_extras(self) -> None:
        base_content = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        existing_line = "@[Safety & Operational Rules](.agents/rules/safety.md)"
        new_line = "@[Kotlin & Gradle Rules](.agents/rules/kotlin-gradle.md)"

        merged, added = merge_agents_with_extras(
            base_content,
            f"{existing_line}\n{new_line}\n{new_line}\n",
        )
        self.assertEqual(added, 1)
        self.assertEqual(merged.count(existing_line), 1)
        self.assertEqual(merged.count(new_line), 1)

        # Merging again into already-merged content adds nothing
        merged_again, added_again = merge_agents_with_extras(
            merged,
            f"{existing_line}\n{new_line}\n",
        )
        self.assertEqual(added_again, 0)
        self.assertEqual(merged_again, merged)

    def test_updates_cleanly_when_extras_md_changes(self) -> None:
        java_line = "@[Java 27 & Gradle Rules](.agents/rules/java-gradle.md)"
        kotlin_line = "@[Kotlin & Gradle Rules](.agents/rules/kotlin-gradle.md)"

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "extras.md").write_text(f"{java_line}\n", encoding="utf-8")
            update_agents_file(target)
            self.assertIn(java_line, (target / "AGENTS.md").read_text(encoding="utf-8"))

            (target / "extras.md").write_text(f"{kotlin_line}\n", encoding="utf-8")
            update_agents_file(target)
            updated = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn(java_line, updated)
            self.assertIn(kotlin_line, updated)

    def test_succeeds_with_base_agents_md_when_extras_missing(self) -> None:
        base_content = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            dest, added, extras_found = update_agents_file(target)

            self.assertFalse(extras_found)
            self.assertEqual(added, 0)
            self.assertEqual(dest.read_text(encoding="utf-8"), base_content)

    def test_refuses_to_update_source_directory(self) -> None:
        with self.assertRaises(ValueError):
            update_agents_file(REPO_ROOT, bundle_root=REPO_ROOT)

    def test_cli_main_and_version_flag(self) -> None:
        original_cwd = Path.cwd()
        extra_line = "@[Java 27 & Gradle Rules](.agents/rules/java-gradle.md)"

        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                (Path(tmp) / "extras.md").write_text(f"{extra_line}\n", encoding="utf-8")

                stdout = io.StringIO()
                stderr = io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    exit_code = main([])

                self.assertEqual(exit_code, 0)
                self.assertEqual(stderr.getvalue(), "")
                self.assertIn("added 1 line(s)", stdout.getvalue())
                self.assertIn(
                    extra_line,
                    (Path(tmp) / "AGENTS.md").read_text(encoding="utf-8"),
                )
            finally:
                os.chdir(original_cwd)

        expected_version = _read_expected_version()
        self.assertEqual(__version__, expected_version)
        version_stdout = io.StringIO()
        with redirect_stdout(version_stdout):
            with self.assertRaises(SystemExit) as ctx:
                main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(expected_version, version_stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
