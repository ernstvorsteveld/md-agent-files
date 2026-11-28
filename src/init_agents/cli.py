"""CLI entry point for init-agents."""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from importlib import resources
from pathlib import Path
import shutil
import sys

from init_agents import __version__

BUNDLED_ENTRIES: tuple[str, ...] = (".agents", "AGENTS.md", "project.template.md")
SKIPPED_DIR_NAMES: frozenset[str] = frozenset({"__pycache__"})
SKIPPED_FILE_NAMES: frozenset[str] = frozenset({".DS_Store"})
SKIPPED_FILE_SUFFIXES: frozenset[str] = frozenset({".pyc", ".pyo"})


class TargetConflictError(Exception):
    """Raised when target files already exist and --force was not specified."""

    def __init__(self, conflicting_paths: list[Path]) -> None:
        self.conflicting_paths = conflicting_paths
        formatted = "\n".join(f"  - {p.as_posix()}" for p in conflicting_paths)
        super().__init__(
            "Refusing to overwrite existing file(s) (use --force to overwrite):\n"
            f"{formatted}"
        )


def _has_bundled_entries(root: Path) -> bool:
    return all((root / entry).exists() for entry in BUNDLED_ENTRIES)


@contextmanager
def resolve_bundle_root(override: Path | None = None) -> Iterator[Path]:
    """Yield the filesystem path containing the bundled .agents directory, AGENTS.md, and project.template.md."""
    if override is not None:
        resolved = override.resolve()
        if not _has_bundled_entries(resolved):
            raise FileNotFoundError(
                f"Bundle root '{resolved}' does not contain {BUNDLED_ENTRIES}."
            )
        yield resolved
        return

    packaged_bundle = resources.files("init_agents").joinpath("_bundle")
    if packaged_bundle.is_dir():
        with resources.as_file(packaged_bundle) as bundle_path:
            if _has_bundled_entries(bundle_path):
                yield bundle_path.resolve()
                return

    repo_root = Path(__file__).resolve().parent.parent.parent
    if _has_bundled_entries(repo_root):
        yield repo_root
        return

    raise FileNotFoundError(
        "Could not locate bundled .agents directory, AGENTS.md, and project.template.md. "
        "Please reinstall init-agents."
    )


def _should_skip(rel_path: Path) -> bool:
    if any(part in SKIPPED_DIR_NAMES for part in rel_path.parts):
        return True
    if rel_path.name in SKIPPED_FILE_NAMES:
        return True
    if rel_path.suffix.lower() in SKIPPED_FILE_SUFFIXES:
        return True
    return False


def _collect_bundle_files(bundle_root: Path) -> list[tuple[Path, Path]]:
    files: list[tuple[Path, Path]] = []
    for entry_name in BUNDLED_ENTRIES:
        entry_path = bundle_root / entry_name
        if not entry_path.exists():
            raise FileNotFoundError(f"Missing bundled entry: {entry_path}")
        if entry_path.is_file():
            rel = Path(entry_name)
            if not _should_skip(rel):
                files.append((entry_path, rel))
        elif entry_path.is_dir():
            for child in sorted(entry_path.rglob("*")):
                if not child.is_file():
                    continue
                rel = child.relative_to(bundle_root)
                if not _should_skip(rel):
                    files.append((child, rel))
    files.sort(key=lambda item: item[1].as_posix())
    return files


def copy_agent_files(
    target_dir: Path,
    *,
    force: bool = False,
    bundle_root: Path | None = None,
) -> list[Path]:
    """Copy bundled .agents/ files, AGENTS.md, and project.template.md into target_dir.

    Raises TargetConflictError if any target path already exists and force is False.
    Returns the list of relative paths written.
    """
    resolved_target = target_dir.resolve()
    with resolve_bundle_root(bundle_root) as source_root:
        if resolved_target == source_root:
            raise ValueError(
                "Target directory is the source template directory itself."
            )

        files_to_copy = _collect_bundle_files(source_root)

        if not force:
            conflicts: list[Path] = []
            for _, rel_path in files_to_copy:
                dest_path = resolved_target / rel_path
                if dest_path.exists() or dest_path.is_symlink():
                    conflicts.append(rel_path)
            if conflicts:
                raise TargetConflictError(conflicts)

        copied: list[Path] = []
        for src_path, rel_path in files_to_copy:
            dest_path = resolved_target / rel_path
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            if dest_path.is_symlink():
                dest_path.unlink()
            shutil.copy2(src_path, dest_path)
            copied.append(rel_path)

        return copied


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="init-agents",
        description=(
            "Copy the bundled .agents directory, AGENTS.md, and project.template.md "
            "into the current working directory."
        ),
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Overwrite existing files in the current working directory.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        copied = copy_agent_files(Path.cwd(), force=args.force)
    except (TargetConflictError, FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Copied {len(copied)} file(s) into {Path.cwd()}:")
    for rel_path in copied:
        print(f"  {rel_path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
