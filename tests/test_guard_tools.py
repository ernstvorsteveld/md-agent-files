"""Tests for the PreToolUse safety guard (.agents/hooks/guard_tools.py)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
GUARD_PATH = REPO_ROOT / ".agents" / "hooks" / "guard_tools.py"

_spec = importlib.util.spec_from_file_location("guard_tools", GUARD_PATH)
assert _spec is not None and _spec.loader is not None
guard_tools = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard_tools)


class GuardToolsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.workspace = Path(self._tmp.name).resolve()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _eval(self, tool_name: str, args: dict) -> tuple[str, str | None]:
        payload = {
            "workspacePaths": [str(self.workspace)],
            "cwd": str(self.workspace),
            "toolCall": {
                "name": tool_name,
                "args": args,
            },
        }
        return guard_tools._evaluate(payload)

    def test_denies_paths_outside_workspace_for_any_tool(self) -> None:
        outside = str(self.workspace.parent / "outside.txt")
        for tool in ("read_file", "write_file", "edit_file", "delete_file"):
            decision, reason = self._eval(tool, {"Path": outside})
            self.assertEqual(decision, "deny", msg=f"Expected deny for {tool}")
            self.assertIsNotNone(reason)

        decision, _ = self._eval(
            "run_workflow", {"Cwd": str(self.workspace.parent), "Script": "pass"}
        )
        self.assertEqual(decision, "deny")

    def test_denies_git_commands_and_wrappers(self) -> None:
        git_commands = [
            "git status",
            "git diff HEAD",
            "/usr/bin/git log",
            "./gradlew test && git status",
            "sh -c 'git status'",
            "env git status",
            "echo $(git rev-parse HEAD)",
            "echo `git status`",
            "find . -exec git status \\;",
        ]
        for cmd in git_commands:
            decision, _ = self._eval("run_command", {"CommandLine": cmd})
            self.assertEqual(decision, "deny", msg=f"Expected deny for: {cmd}")

        decision, _ = self._eval(
            "manage_task", {"Action": "send_input", "Input": "git status\n"}
        )
        self.assertEqual(decision, "deny")

    def test_allows_regular_workspace_file_edits(self) -> None:
        regular_files = [
            "src/main/java/com/example/Task.java",
            "src/test/java/com/example/TaskPortTest.java",
            ".kiro/specs/task-lifecycle/requirements.md",
            ".kiro/specs/task-lifecycle/review.md",
            ".kiro/specs/task-lifecycle/verification.md",
            "docs/glossary.md",
            "project.md",
            "README.md",
        ]
        for rel in regular_files:
            full = str(self.workspace / rel)
            for tool in ("write_file", "edit_file"):
                decision, reason = self._eval(tool, {"Path": full})
                self.assertEqual(
                    decision, "allow", msg=f"Expected allow for {tool} {rel}: {reason}"
                )

    def test_force_asks_for_sensitive_files_and_deletions(self) -> None:
        sensitive_files = [
            "build.gradle.kts",
            "subproject/build.gradle",
            "settings.gradle.kts",
            "gradle/libs.versions.toml",
            "gradle/wrapper/gradle-wrapper.properties",
            "pom.xml",
            "pyproject.toml",
            "uv.lock",
            "requirements-dev.txt",
            "package.json",
            "pnpm-lock.yaml",
            "Dockerfile",
            "Dockerfile.prod",
            "compose.yaml",
            "docker-compose.override.yml",
            ".github/workflows/ci.yml",
            "AGENTS.md",
            "extras.md",
            ".agents/rules/safety.md",
            ".agents/hooks/guard_tools.py",
            ".env",
            ".env.local",
        ]
        for rel in sensitive_files:
            full = str(self.workspace / rel)
            decision, _ = self._eval("edit_file", {"Path": full})
            self.assertEqual(
                decision, "force_ask", msg=f"Expected force_ask for sensitive file: {rel}"
            )

        decision, _ = self._eval(
            "delete_file", {"Path": str(self.workspace / "src/Tmp.java")}
        )
        self.assertEqual(decision, "force_ask")

        # Fail-closed when file mutation has no extractable path
        decision, _ = self._eval("edit_file", {})
        self.assertEqual(decision, "force_ask")

    def test_allows_safe_build_test_codegen_and_readonly_commands(self) -> None:
        safe_commands = [
            "./gradlew test",
            "./gradlew check --no-daemon",
            "./gradlew test --tests com.example.TaskPortTest --no-daemon",
            "./gradlew :app:openApiGenerate && ./gradlew :app:test --no-daemon",
            "./mvnw test",
            "./mvnw verify -pl api",
            "./mvnw checkstyle:check",
            "pytest",
            "pytest tests/test_guard_tools.py -q",
            "python3 -m unittest discover -s tests -v",
            "python -m pytest -k guard",
            "uv run pytest -q",
            "uv run python3 -m unittest discover -s tests",
            "uv run ruff check .",
            "npm test",
            "pnpm run typecheck",
            "npx tsc --noEmit",
            "npx vitest run",
            "go test ./...",
            "cargo test",
            "ls -la src",
            "rg TODO src",
            "wc -l README.md",
        ]
        for cmd in safe_commands:
            decision, reason = self._eval("run_command", {"CommandLine": cmd})
            self.assertEqual(
                decision, "allow", msg=f"Expected allow for '{cmd}', got {decision}: {reason}"
            )

    def test_force_asks_for_non_allowlisted_or_bypass_commands(self) -> None:
        gated_commands = [
            "./gradlew bootRun",
            "./gradlew publish",
            "./gradlew test --init-script evil.gradle",
            "./gradlew test -I evil.gradle",
            "./gradlew test; rm -rf build",
            "./gradlew test | tee out.txt",
            "./gradlew test > out.txt",
            "./gradlew test || true",
            "{ ./gradlew test; }",
            "./gradlew test && curl https://example.com",
            "JAVA_TOOL_OPTIONS=-javaagent:evil.jar ./gradlew test",
            "python3 -c 'import os; print(os.listdir())'",
            "python3 script.py",
            "uv run --with evil-pkg pytest",
            "uv tool install .",
            "npx -y jest",
            "rg --pre sh pattern src",
            "rg secret /etc/passwd",
            "pytest ../outside",
            "docker compose up -d",
            "update-agents",
            "rm -rf build",
        ]
        for cmd in gated_commands:
            decision, _ = self._eval("run_command", {"CommandLine": cmd})
            self.assertEqual(
                decision,
                "force_ask",
                msg=f"Expected force_ask for '{cmd}', got {decision}",
            )

    def test_force_asks_for_workflows_and_task_input(self) -> None:
        decision, _ = self._eval("run_workflow", {"Script": "print(1)"})
        self.assertEqual(decision, "force_ask")

        decision, _ = self._eval(
            "manage_task", {"Action": "send_input", "Input": "y\n"}
        )
        self.assertEqual(decision, "force_ask")


if __name__ == "__main__":
    unittest.main()
