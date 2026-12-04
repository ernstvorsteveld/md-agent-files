# init-agents

Cross-platform CLI (macOS, Linux, Windows) that copies the bundled `.agents/` directory (excluding `__pycache__`, `*.pyc`, `*.pyo`, and `.DS_Store`), `AGENTS.md`, and `project.template.md` into your current working directory.

## Requirements

- Python 3.10+

## Bundled Layout

```text
.
├── AGENTS.md                           # Global entrypoint composing rules + project.md
├── project.template.md                 # Project-specific placeholders (copy to project.md)
└── .agents/
    ├── rules/                          # Core invariants (safety, SDD, DDD, hexagonal, TDD, stack rules)
    ├── agents/                         # Isolated worker role definitions (7 roles)
    ├── skills/                         # Reusable runbooks, templates, and spec-orchestrator workflow
    ├── hooks.json                      # PreToolUse hook configuration
    └── hooks/                          # Deterministic safety guard script (guard_tools.py)
```

## Installation

You only need to install `init-agents` **once**. Afterward, you can call `init-agents` from any directory.

### Using `uv` (recommended)

From the root of this repository:

```sh
uv tool install .
```

Or from any other directory (passing the path to this repository or a Git URL):

```sh
uv tool install /path/to/md-agent-files
# or from Git:
uv tool install git+https://github.com/<org>/<repo>.git
```

#### What `uv tool install` does

1. **Builds the package**: Reads `pyproject.toml` and uses `hatchling` to package `src/init_agents` together with a bundled copy of `.agents/` (excluding `__pycache__`, `*.pyc`, `*.pyo`, `.DS_Store`), `AGENTS.md`, and `project.template.md`.
2. **Creates an isolated environment**: Installs the package into its own managed virtual environment under uv's tool directory (default `~/.local/share/uv/tools/init-agents` on macOS/Linux, `%APPDATA%\uv\tools\init-agents` on Windows) without modifying your system Python or any project virtual environment.
3. **Exposes the `init-agents` command**: Places the `init-agents` executable in uv's tool bin directory (default `~/.local/bin` on macOS/Linux, `%USERPROFILE%\.local\bin` on Windows). As long as that directory is on your `PATH`, you can run `init-agents` from anywhere.
4. **Leaves the current directory untouched**: Installing only registers the CLI; files are copied only when you run `init-agents`.

### Using `pipx`

```sh
pipx install .
# or from another directory:
pipx install /path/to/md-agent-files
```

### Using `pip`

```sh
python3 -m pip install .
# or from another directory:
python3 -m pip install /path/to/md-agent-files
```

*(On Windows, use `py -m pip install .` if `python3` is not on your `PATH`.)*

### Installing into a custom directory

- **With `uv`**:
  ```sh
  UV_TOOL_DIR=/path/to/tools UV_TOOL_BIN_DIR=/path/to/bin uv tool install /path/to/md-agent-files
  ```
- **With `pipx`**:
  ```sh
  PIPX_HOME=/path/to/pipx PIPX_BIN_DIR=/path/to/bin pipx install /path/to/md-agent-files
  ```
- **With a standalone virtual environment** (macOS / Linux / Windows):
  ```sh
  python3 -m venv /path/to/venv
  /path/to/venv/bin/pip install /path/to/md-agent-files
  # Executable: /path/to/venv/bin/init-agents (Windows: \Scripts\init-agents.exe)
  ```

*(Ensure the chosen `bin` / `Scripts` directory is on your `PATH` to invoke `init-agents` directly.)*

## Updating After Editing `.agents/`, `AGENTS.md`, or `project.template.md`

A standard install bundles a snapshot of `.agents/`, `AGENTS.md`, and `project.template.md`. If you edit files in this repository later, either:

- **Reinstall** to pick up the updated snapshot:
  ```sh
  uv tool install --force --reinstall /path/to/md-agent-files
  # or: pipx install --force /path/to/md-agent-files
  ```
- **Or install in editable mode** so `init-agents` always copies the latest files live from this repository:
  ```sh
  uv tool install --editable /path/to/md-agent-files
  # or: pipx install --editable /path/to/md-agent-files
  ```

## Usage

Navigate to the target project directory and run:

```sh
cd /path/to/your-project
init-agents
```

After running `init-agents`, create `project.md` in the root of your project (for example by copying or renaming `project.template.md`) and fill in your project-specific choices. `AGENTS.md` includes `project.md`, and `init-agents` never creates or overwrites `project.md`.

- By default, `init-agents` refuses to overwrite existing files and exits with a non-zero status code without modifying anything.
- Pass `--force` (or `-f`) to overwrite existing files:
  ```sh
  init-agents --force
  ```
- Check the installed version:
  ```sh
  init-agents --version
  ```

### Updating `AGENTS.md` with `extras.md`

To add project-specific lines (for example `@[Java & Gradle Rules](.agents/rules/java-gradle.md)`) that survive overwriting bundled files with `init-agents --force`, place those lines in `extras.md` at your project root and run:

```sh
update-agents
```

`update-agents` recreates `AGENTS.md` from the bundled base `AGENTS.md` plus any lines from `extras.md` not already present in `AGENTS.md`. It is idempotent (safe to run repeatedly) and succeeds with the base `AGENTS.md` if `extras.md` is missing.

## Uninstall

```sh
uv tool uninstall init-agents
# or: pipx uninstall init-agents
# or: python3 -m pip uninstall init-agents
```
