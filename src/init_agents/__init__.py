"""Cross-platform CLI to copy bundled .agents files, AGENTS.md, and project.template.md into the current directory."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version as _package_version
from pathlib import Path
import re
import sys


def _read_pyproject_version(pyproject_path: Path) -> str | None:
    if not pyproject_path.is_file():
        return None
    content = pyproject_path.read_text(encoding="utf-8")
    if sys.version_info >= (3, 11):
        import tomllib

        data = tomllib.loads(content)
        project = data.get("project")
        if isinstance(project, dict) and project.get("name") == "init-agents":
            ver = project.get("version")
            if isinstance(ver, str):
                return ver
        return None

    in_project = False
    name_matches = False
    ver: str | None = None
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith("[") and line.endswith("]"):
            in_project = line == "[project]"
            continue
        if not in_project:
            continue
        if match := re.match(r'^name\s*=\s*["\']([^"\']+)["\']', line):
            name_matches = match.group(1) == "init-agents"
        elif match := re.match(r'^version\s*=\s*["\']([^"\']+)["\']', line):
            ver = match.group(1)
    return ver if name_matches else None


def _resolve_version() -> str:
    pyproject_version = _read_pyproject_version(
        Path(__file__).resolve().parent.parent.parent / "pyproject.toml"
    )
    if pyproject_version is not None:
        return pyproject_version
    try:
        return _package_version("init-agents")
    except PackageNotFoundError:
        return "0.0.0"


__version__ = _resolve_version()
