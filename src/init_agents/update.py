"""CLI entry point for update-agents."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from init_agents import __version__
from init_agents.cli import resolve_bundle_root

AGENTS_FILENAME = "AGENTS.md"
EXTRAS_FILENAME = "extras.md"


def merge_agents_with_extras(base_content: str, extras_content: str) -> tuple[str, int]:
    """Append non-duplicate lines from extras_content onto base_content.

    Lines (ignoring leading/trailing whitespace) that already exist in base_content
    or appeared earlier in extras_content are skipped, making repeated merges idempotent.
    Returns (merged_content, added_non_blank_line_count).
    """
    existing_lines = {
        line.strip() for line in base_content.splitlines() if line.strip()
    }
    kept_lines: list[str] = []
    added_count = 0

    for raw_line in extras_content.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            if kept_lines and kept_lines[-1] != "":
                kept_lines.append("")
            continue
        if stripped in existing_lines:
            continue
        existing_lines.add(stripped)
        kept_lines.append(raw_line)
        added_count += 1

    while kept_lines and kept_lines[-1] == "":
        kept_lines.pop()

    if added_count == 0:
        return base_content, 0

    merged = base_content.rstrip("\n") + "\n" + "\n".join(kept_lines) + "\n"
    return merged, added_count


def update_agents_file(
    target_dir: Path,
    *,
    bundle_root: Path | None = None,
) -> tuple[Path, int, bool]:
    """Recreate AGENTS.md in target_dir from bundled AGENTS.md plus local extras.md.

    If extras.md does not exist in target_dir, writes the bundled base AGENTS.md.
    Returns (agents_path, added_line_count, extras_found).
    """
    resolved_target = target_dir.resolve()
    with resolve_bundle_root(bundle_root) as source_root:
        if resolved_target == source_root:
            raise ValueError(
                "Target directory is the source template directory itself."
            )

        base_agents_path = source_root / AGENTS_FILENAME
        if not base_agents_path.is_file():
            raise FileNotFoundError(f"Missing bundled entry: {base_agents_path}")
        base_content = base_agents_path.read_text(encoding="utf-8")

    extras_path = resolved_target / EXTRAS_FILENAME
    extras_found = extras_path.exists()
    if extras_found:
        extras_content = extras_path.read_text(encoding="utf-8")
        merged_content, added_count = merge_agents_with_extras(
            base_content, extras_content
        )
    else:
        merged_content = base_content
        added_count = 0

    dest_path = resolved_target / AGENTS_FILENAME
    if dest_path.is_symlink():
        dest_path.unlink()
    dest_path.write_text(merged_content, encoding="utf-8")
    return dest_path, added_count, extras_found


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="update-agents",
        description=(
            "Recreate AGENTS.md in the current working directory from the bundled "
            "AGENTS.md and any non-duplicate lines in extras.md."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)

    try:
        dest_path, added_count, extras_found = update_agents_file(Path.cwd())
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if extras_found:
        print(
            f"Updated {dest_path.name} in {dest_path.parent} "
            f"(added {added_count} line(s) from {EXTRAS_FILENAME})."
        )
    else:
        print(
            f"Updated {dest_path.name} in {dest_path.parent} "
            f"({EXTRAS_FILENAME} not found; wrote base {AGENTS_FILENAME})."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
