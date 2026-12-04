# Orchestration Rules (Spec-Driven Orchestrator-Worker Workflow)

Execute capabilities via `.agents/skills/spec-orchestrator/SKILL.md` (state machine, handoff contract) and worker role definitions in `.agents/agents/`:

1. **Orchestrator-Worker**: Main session = **Orchestrator** (state, `safety.md` scoping, dispatch, retries, approvals); never authors specs/tests/code (only `[x]` in `tasks.md`). Delegate to 7 isolated workers defined under `.agents/agents/` (`specifier.md`, `architect.md`, `technical-lead.md`, `critic-validator.md`, `test-author.md`, `implementer.md`, `runtime-verifier.md`).
2. **Evaluator-Optimizer**: Gate every spec phase with `Critic/Validator` (`review.md` `PASS`), and every Phase 4 TDD slice after Green with parallel `Critic/Validator` (`review.md` `PASS`, auditing tests + code together; Red critique optional for complex boundaries) and `Runtime Tester/Verifier` (`verification.md` `PASS`); max **3 iterations** before escalating.
3. **Blackboard Handoff**: Workers share **zero chat history**; communicate solely via `.kiro/specs/<capability-name>/` (`requirements.md`, `design.md`, `tasks.md`, `review.md`, `verification.md`), `docs/glossary.md`, `<openapi-spec>`, and workspace files.
4. **Safety Scoping**: Workers inherit `safety.md`. Orchestrator gets user permission for exact files/commands before each phase/slice; workers stay in scope or escalate.
