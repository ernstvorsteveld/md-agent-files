# Agent Files Size Breakdown

Size summary across all **35 bundled files** (`AGENTS.md`, `project.template.md`, and `.agents/`), with tokens approximated at `~bytes / 4`.

## Bundled Summary

| Category | Files | Lines | Words | Bytes | ~Tokens | Loaded When |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Always-on** (`AGENTS.md` + 8 core rules) | 9 | 114 | 1,320 | 11,399 | ~2,850 | Every session |
| **Optional rules** (`java-gradle`, `kotlin-gradle`, `agents-extras`) | 3 | 60 | 966 | 10,114 | ~2,529 | Pick 1 stack (~1.1k tok) |
| **Worker roles** (`.agents/agents/*.md`) | 7 | 258 | 1,691 | 15,565 | ~3,891 | 1 per worker (~550 tok each) |
| **Skills & templates** (`.agents/skills/`) | 13 | 498 | 3,436 | 27,549 | ~6,887 | On-demand |
| **Project template** (`project.template.md`) | 1 | 48 | 221 | 2,145 | ~536 | Copied to `project.md` |
| **Safety hooks** (`.agents/hooks.json` + `.agents/hooks/guard_tools.py`) | 2 | 492 | 1,413 | 14,401 | 0 | Runtime script (not in prompt) |
| **Total** | **35** | **1,470** | **9,047** | **81,173** | **~16,693** | *(~16.7k text, 0 for hooks)* |

## Per-Worker Prompt Footprint

- **Baseline always-on context** (`AGENTS.md` + 8 core rules + 1 stack rule + `project.md`): **~4.5k tokens** (~18 KB).
- **Per-worker role file** (`.agents/agents/*.md`): **35–38 lines / ~500–600 tokens** each.
- **Orchestrator skill** (`.agents/skills/spec-orchestrator/SKILL.md`): **62 lines / ~1,065 tokens**.

## Re-Measuring

```sh
find AGENTS.md project.template.md .agents -type f ! -name '.DS_Store' ! -name '*.pyc' ! -name '*.pyo' ! -path '*/__pycache__/*' | sort | tr '\n' '\0' | xargs -0 wc -lwc
```
