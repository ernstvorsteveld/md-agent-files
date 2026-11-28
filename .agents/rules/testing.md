# Testing & TDD Rules

For the Java test stack (JUnit 5, AssertJ, Awaitility, REST Assured, ArchUnit, Testcontainers, WireMock, and test file paths/naming), see `.agents/rules/java-gradle.md`.

1. **Test Only Through Inbound Boundaries**
   - **1A. Inbound Ports (`ports.in`)**
     - Write domain behavioral tests exclusively against `ports.in` interfaces.
     - **At least one test suite per inbound port**: create at least one dedicated test file for every `ports.in` use-case or query interface, sharing real infrastructure lifecycle and real adapter wiring via a shared test support helper with per-test database isolation.
     - **No isolated unit tests**: do not write standalone unit tests targeting internal `domain` classes, value objects, or `adapters.out` directly. All domain invariants, state transitions, and outbound integrations are exercised through `ports.in` or HTTP API tests.
     - **No direct domain behavior calls in tests**: never invoke domain behavior, state-transition, or evaluation methods (e.g., `task.update(...)`, `task.isExecutable(...)`, `context.evaluate(...)`) directly inside tests—even on domain objects returned by `ports.in`.
     - Even when an EARS requirement describes a domain-level contract, trigger and verify it exclusively by invoking `ports.in` use cases or queries (tests may construct input value objects/commands/queries, wire real components, and read returned domain getters for assertions only).
   - **1B. HTTP APIs (`adapters.in.rest`)**
     - Every HTTP REST API defined in the project must always have a dedicated API test suite over real HTTP.
     - Verify the full HTTP contract—status codes (`200`, `202`, `4xx`, `5xx`), request/response payloads, query parameters, and uniform `ErrorResponsePayload`—over real HTTP wired against the real `application`, `domain`, and `adapters.out` layers (using real containerized infrastructure / HTTP stubs, with zero code mocking).

2. **Outside-In Test-Driven Development (TDD)**
   - Always follow the Red -> Green -> Refactor cycle at the inbound boundaries (`ports.in` and, when an HTTP REST API is involved, `adapters.in.rest`):
     1. **Red**: Write a focused, failing `ports.in` test (and HTTP API test for HTTP endpoints) specifying the desired behavior from the Kiro spec first.
     2. **Green**: Implement the minimal `ports`, `domain`, `application`, and `adapters` (`adapters.in` / `adapters.out`) code required to make the test pass.
     3. **Refactor**: Improve domain design and clarity while keeping all tests green.
   - Do not write production behavior before writing the failing inbound boundary test that specifies it.

3. **Executable Specifications & Async Assertions**
   - Map every Kiro EARS acceptance criterion in `.kiro/specs/<capability-name>/requirements.md` 1-to-1 to expressive, behavior-focused tests.
   - For asynchronous command handling (see `.agents/rules/command-handling.md`), wait for eventual state changes with an async polling assertion library — never use fixed sleeps.
   - Reference the corresponding requirement ID where helpful for traceability.

4. **Zero Code Mocking — Real Infrastructure & HTTP Stubbing**
   - Never mock domain, application, port, or adapter classes/interfaces in code (no mocking frameworks, and no hand-written mock/fake implementations bypassing real adapters).
   - Wire the real `application`, `domain` core, and `adapters.out` implementations in `ports.in` and HTTP API tests.
   - For standard external components (e.g., databases, message brokers), spin up real containerized instances.
   - For external HTTP APIs, stub the HTTP boundary over the wire.

5. **Architecture Verification**
   - Maintain an automated architecture test suite verifying the cycle-free hexagonal dependency rules defined in `.agents/rules/architecture.md` and the inbound-boundary test conventions above (every `ports.in` interface and HTTP controller has a matching test suite, behavioral tests live only at inbound boundaries, and tests do not call domain behavior methods directly).
   - Run architecture tests alongside `ports.in` and HTTP API tests on every change.
