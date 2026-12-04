"""Tests for the init-agents CLI."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import re
import tempfile
import unittest

from init_agents import __version__
from init_agents.cli import TargetConflictError, copy_agent_files, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _read_expected_version() -> str:
    content = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', content, re.MULTILINE)
    assert match is not None, "Could not find version in pyproject.toml"
    return match.group(1)


class InitAgentsCliTest(unittest.TestCase):
    def test_copies_agents_directory_and_agents_md_excluding_pycache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            copied = copy_agent_files(target)

            self.assertGreater(len(copied), 0)
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertTrue((target / "project.template.md").is_file())
            self.assertFalse((target / "project.md").exists())
            self.assertTrue((target / ".agents" / "hooks.json").is_file())
            self.assertTrue((target / ".agents" / "hooks" / "guard_tools.py").is_file())
            self.assertTrue((target / ".agents" / "rules" / "safety.md").is_file())
            self.assertTrue(
                (target / ".agents" / "rules" / "orchestration.md").is_file()
            )
            self.assertFalse((target / ".agents" / "rules" / "project.md").exists())
            for role_file in (
                "specifier.md",
                "architect.md",
                "technical-lead.md",
                "critic-validator.md",
                "test-author.md",
                "implementer.md",
                "runtime-verifier.md",
            ):
                self.assertTrue(
                    (target / ".agents" / "agents" / role_file).is_file(),
                    f"Missing copied role file: {role_file}",
                )
            self.assertTrue(
                (target / ".agents" / "skills" / "kiro-sdd" / "SKILL.md").is_file()
            )
            self.assertTrue(
                (
                    target / ".agents" / "skills" / "spec-orchestrator" / "SKILL.md"
                ).is_file()
            )
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "spec-orchestrator"
                    / "resources"
                    / "review-template.md"
                ).is_file()
            )
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "spec-orchestrator"
                    / "resources"
                    / "verification-template.md"
                ).is_file()
            )
            self.assertTrue(
                (target / ".agents" / "skills" / "docker-compose" / "SKILL.md").is_file()
            )
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "docker-compose"
                    / "resources"
                    / "dockerignore-template"
                ).is_file()
            )
            self.assertFalse((target / ".agents" / "rules" / "docker.md").exists())
            self.assertTrue(
                (target / ".agents" / "skills" / "openapi-rest" / "SKILL.md").is_file()
            )
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "openapi-rest"
                    / "resources"
                    / "common-schemas.yaml"
                ).is_file()
            )
            self.assertFalse((target / ".agents" / "rules" / "openapi.md").exists())
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "java-gradle-bootstrap"
                    / "SKILL.md"
                ).is_file()
            )
            self.assertTrue(
                (
                    target
                    / ".agents"
                    / "skills"
                    / "kotlin-gradle-bootstrap"
                    / "SKILL.md"
                ).is_file()
            )
            self.assertEqual(
                (target / "AGENTS.md").read_text(encoding="utf-8"),
                (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (target / "project.template.md").read_text(encoding="utf-8"),
                (REPO_ROOT / "project.template.md").read_text(encoding="utf-8"),
            )

            all_copied = list(target.rglob("*"))
            self.assertFalse(any(p.name == "__pycache__" for p in all_copied))
            self.assertFalse(any(p.suffix in {".pyc", ".pyo"} for p in all_copied))

    def test_refuses_to_overwrite_existing_files_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            existing = target / "AGENTS.md"
            existing.write_text("custom content", encoding="utf-8")

            with self.assertRaises(TargetConflictError) as ctx:
                copy_agent_files(target, force=False)

            self.assertIn(Path("AGENTS.md"), ctx.exception.conflicting_paths)
            self.assertEqual(existing.read_text(encoding="utf-8"), "custom content")
            self.assertFalse((target / ".agents").exists())

    def test_overwrites_existing_files_with_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            existing = target / "AGENTS.md"
            existing.write_text("custom content", encoding="utf-8")
            project_config = target / "project.md"
            project_config.write_text("my project config", encoding="utf-8")

            copy_agent_files(target, force=True)

            self.assertEqual(
                existing.read_text(encoding="utf-8"),
                (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                project_config.read_text(encoding="utf-8"),
                "my project config",
            )
            self.assertTrue((target / "project.template.md").is_file())
            self.assertTrue((target / ".agents" / "hooks.json").is_file())

    def test_cli_main_copies_into_cwd_and_rejects_second_run_without_force(self) -> None:
        original_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                stdout = io.StringIO()
                stderr = io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    exit_code = main([])

                self.assertEqual(exit_code, 0)
                self.assertEqual(stderr.getvalue(), "")
                self.assertTrue((Path(tmp) / "AGENTS.md").is_file())
                self.assertTrue((Path(tmp) / "project.template.md").is_file())
                self.assertFalse((Path(tmp) / "project.md").exists())
                self.assertTrue((Path(tmp) / ".agents" / "rules" / "safety.md").is_file())

                stdout2 = io.StringIO()
                stderr2 = io.StringIO()
                with redirect_stdout(stdout2), redirect_stderr(stderr2):
                    exit_code2 = main([])

                self.assertEqual(exit_code2, 1)
                self.assertIn("--force", stderr2.getvalue())

                stdout3 = io.StringIO()
                stderr3 = io.StringIO()
                with redirect_stdout(stdout3), redirect_stderr(stderr3):
                    exit_code3 = main(["--force"])

                self.assertEqual(exit_code3, 0)
                self.assertEqual(stderr3.getvalue(), "")
            finally:
                os.chdir(original_cwd)

    def test_refuses_to_copy_into_source_directory(self) -> None:
        with self.assertRaises(ValueError):
            copy_agent_files(REPO_ROOT, force=True, bundle_root=REPO_ROOT)

    def test_version_flag(self) -> None:
        expected_version = _read_expected_version()
        self.assertEqual(__version__, expected_version)
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as ctx:
                main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(expected_version, stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
