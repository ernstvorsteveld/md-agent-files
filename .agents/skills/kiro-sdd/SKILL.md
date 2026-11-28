---
name: kiro-sdd
description: >-
  Runbook for Kiro Spec-Driven Development in this DDD/Hexagonal project.
  Use this skill whenever starting a new capability, refining requirements, designing
  domain/ports/adapters changes, or executing tasks from `.kiro/specs/<capability-name>/`.
---

# Kiro Spec-Driven Development Runbook

Follow this 4-phase workflow strictly for every capability. Never skip an approval gate. For Java 27 / Gradle package paths and test tooling, see `.agents/rules/java-gradle.md`.

## Directory Convention

Specs are organized as **living domain capabilities** under `.kiro/specs/`, sharing a single Ubiquitous Language glossary:

```text
.kiro/specs/
├── glossary.md              # Shared Ubiquitous Language across all capabilities
└── <capability-name>/
    ├── requirements.md      # Phase 1: User stories + EARS acceptance criteria
    ├── design.md            # Phase 2: DDD model, ports, application, adapters, test mapping
    └── tasks.md             # Phase 3: Ordered TDD task checklist linked to requirement IDs
```

---

## Phase 1: Requirements (`requirements.md`)

1. Use the template in [requirements-template.md](./resources/requirements-template.md).
2. Capture clear user stories (`As a ..., I want ..., so that ...`).
3. Express every acceptance criterion in **EARS** (Easy Approach to Requirements Syntax):
   - **Ubiquitous**: `The <system> shall <response>.`
   - **Event-driven**: `WHEN <trigger>, the <system> shall <response>.`
   - **State-driven**: `WHILE <state>, the <system> shall <response>.`
   - **Unwanted behavior**: `IF <condition>, THEN the <system> shall <response>.`
   - **Optional**: `WHERE <feature>, the <system> shall <response>.`
4. Number every requirement and criterion (`1.1`, `1.2`, `2.1`, ...) so `design.md`, `tasks.md`, and tests can reference them directly.
5. **Approval Gate**: Present `requirements.md` and ask the user for explicit approval before moving to Phase 2.

---

## Phase 2: Design (`design.md`)

1. Use the template in [design-template.md](./resources/design-template.md).
2. Map each requirement onto the hexagonal architecture (see `.agents/rules/architecture.md` and `.agents/rules/java-gradle.md`):
   - **Ubiquitous Language & Domain Core** (`domain.model` & `domain.services`): aggregates, entities, value objects, domain invariants, domain events (including `CommandId` / `CommandStoredEvent` per `.agents/rules/command-handling.md`), domain exceptions, and pure domain services.
   - **Ports** (`ports.in` & `ports.out`): inbound use-case/query interfaces, commands/queries (with `pageNumber`/`pageSize` on collection queries), outbound SPI/repository interfaces.
   - **Application Services** (`application`): 1-to-1 use-case/query implementations of `ports.in` and dedicated async command handlers (orchestration only, following `.agents/rules/command-handling.md`).
   - **Adapters** (`adapters.in` & `adapters.out`): driving adapters (e.g., `adapters.in.rest` implementing generated OpenAPI interfaces) and driven adapters (persistence, async event bus, external clients).
   - **Testing Strategy**: 1-to-1 mapping from EARS criteria to expressive inbound-boundary tests (`ports.in` and, for HTTP APIs, `adapters.in.rest` HTTP API tests; eventual async assertions with no fixed sleeps; no isolated unit tests, no code mocking; containerized infrastructure and wire-level HTTP stubs), plus automated architecture boundary checks (see `.agents/rules/testing.md` and `.agents/rules/java-gradle.md`).
3. Verify zero dependency cycles (`adapters -> ports -> domain.model`; `application -> ports + domain core`).
4. **Approval Gate**: Present `design.md` and ask the user for explicit approval before moving on.
5. **OpenAPI Contract Gate (if HTTP REST API is involved)**: Update `<openapi-spec>` (contract-first per `.agents/rules/openapi.md` and `.agents/rules/project.md`) and obtain explicit user approval before writing `tasks.md`.

---

## Phase 3: Tasks (`tasks.md`)

1. Use the template in [tasks-template.md](./resources/tasks-template.md).
2. Break the design into small, ordered outside-in TDD slices driven through inbound boundaries (`ports.in` and `adapters.in.rest`):
   - Define `ports.in` / `ports.out` contracts and test harness (real wiring + containerized infrastructure and/or HTTP stubs if needed)
   - For each capability/EARS requirement group: write failing `ports.in` tests first (Red), then implement `domain` core, `application` (intake service + async command handler when mutating), and real `adapters.out` to pass (Green), then refactor
   - When an HTTP REST API is involved: generate OpenAPI server stubs outside `./src`, write failing HTTP API tests under `adapters.in.rest`, implement the controller delegating to `ports.in`, and update `<http-examples-doc>`
   - Verify automated architecture boundary rules pass
3. Every task must reference its requirement IDs (e.g., `_Requirements: 1.1, 1.2_`).
4. **Approval Gate**: Present `tasks.md` and ask the user for explicit approval before writing any test or production code.

---

## Phase 4: TDD Execution

For each unchecked task in `tasks.md`, strictly in order:

1. **Plan**: Briefly state the files to create/edit for the task (per `.agents/rules/workflow.md`).
2. **Red**: Write the failing inbound-boundary test(s) corresponding to the referenced EARS acceptance criteria (see `.agents/rules/testing.md` and `.agents/rules/java-gradle.md`).
3. **Green**: Write the minimal production code (and update `<http-examples-doc>` when HTTP endpoints change) to make the test(s) pass.
4. **Refactor**: Clean up design/readability while keeping all tests green.
5. **Verify**: Ask the user for permission before running test commands (per `.agents/rules/safety.md`).
6. **Check Off**: Update `- [ ]` to `- [x]` in `.kiro/specs/<capability-name>/tasks.md`.
7. **Sync Glossary**: Ensure any new or refined domain terms are captured in `.kiro/specs/glossary.md`.

---

## Updating Existing Capabilities

When behavior changes or a bug reveals an undocumented rule:

1. **Locate the owning capability** under `.kiro/specs/<capability-name>/` (never duplicate the same invariant in a second capability).
2. **Update `requirements.md` in place** (keep existing EARS IDs stable or mark obsolete ones `*(Retired)*` by default; remove and renumber cleanly when requested, syncing all references), sync `.kiro/specs/glossary.md` if terms changed, and obtain user approval.
3. **Update `design.md` (and `<openapi-spec>` if HTTP contracts change) in place** if domain types, ports, or adapters change, and obtain user approval.
4. **Append an incremental TDD section** to `tasks.md` referencing the added/changed requirement IDs, and obtain user approval.
5. **Execute via outside-in TDD** through `ports.in` (and `adapters.in.rest` HTTP API tests, when applicable), updating or retiring the corresponding tests (and `<http-examples-doc>` if HTTP endpoints changed).
