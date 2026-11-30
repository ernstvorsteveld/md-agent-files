# Spec-Driven Development (Kiro SDD) Rules

Follow Kiro SDD under `.kiro/specs/<capability-name>/` using `.agents/skills/kiro-sdd/SKILL.md`.

## 3-Phase Spec Gate

Obtain explicit approval for each artifact before proceeding (never write tests/code before all three are approved):

1. **`requirements.md`**: User stories + numbered EARS criteria (`WHEN ... the system shall ...`, `IF ... THEN ...`, `WHILE ...`, `The system shall ...`).
2. **`design.md`**: DDD/Hexagonal mapping (`domain`, `ports.in`/`ports.out`, `application`, `adapters.in`/`adapters.out`, error handling, inbound-boundary + architecture test mapping). If HTTP REST API: also update and get approval for `<openapi-spec>` before `tasks.md`.
3. **`tasks.md`**: Ordered TDD checklist (`- [ ] 1.`, `- [ ] 1.1`) referencing requirement IDs (`_Requirements: 1.1, 1.2_`).

## Living Specs & Execution

- **By domain capability**: Group by lasting capability (e.g., `task-lifecycle`), never tickets/PRs. Each rule has one owning `requirements.md`.
- **Shared glossary**: Maintain all Ubiquitous Language terms in `docs/glossary.md` as a Markdown table (not a bulleted list); do not add `## Glossary` sections to `requirements.md`.
- **Update in place**: On changes or bug fixes, update the owning `requirements.md` (and `design.md` / `<openapi-spec>` if needed) with approval, append an incremental TDD section to `tasks.md`, and update tests.
- **Requirement IDs**: Keep EARS IDs stable (mark obsolete `*(Retired)*`) by default; remove/renumber only when requested, syncing all references.
- **Discipline**: Execute `tasks.md` in order (Red -> Green -> Refactor); mark `[x]` only when tests pass. Stop and update specs with approval if assumptions change.
