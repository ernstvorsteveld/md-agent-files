# Testing & TDD Rules

1. **Inbound Boundaries Only**
   - **`ports.in`**: Write behavioral tests exclusively against `ports.in` (>=1 dedicated test file per `ports.in` interface, sharing real infrastructure/wiring via a test support helper with per-test DB isolation).
     - **No isolated unit tests** targeting `domain` classes, VOs, or `adapters.out` directly.
     - **No direct domain behavior calls**: Never call domain behavior/transition/evaluation methods (`task.update(...)`, `task.isExecutable(...)`, `context.evaluate(...)`) directly—even on objects returned by `ports.in`. Tests may only build input VOs/commands/queries, wire real components, and read getters for assertions.
   - **`adapters.in.rest`**: Every HTTP API requires a dedicated real-HTTP test suite verifying status codes (`200`, `202`, `4xx`, `5xx`), payloads, query params, and `ErrorResponsePayload` wired to real `application`/`domain`/`adapters.out`.
2. **Outside-In TDD**: Red -> Green -> Refactor at inbound boundaries; never write production behavior before a failing inbound test specifies it.
3. **EARS & Async**: Map `.kiro/specs/<capability-name>/requirements.md` EARS criteria 1-to-1 to tests (referencing IDs where helpful). Verify async command outcomes with polling assertions—never fixed sleeps.
4. **Zero Code Mocking**: No mocking frameworks or hand-written fakes bypassing real adapters. Use real containers for databases/brokers and wire-level HTTP stubs for external HTTP APIs.
5. **Architecture Tests**: Maintain and run automated architecture tests on every change verifying hexagonal dependencies and all inbound-boundary test conventions.
