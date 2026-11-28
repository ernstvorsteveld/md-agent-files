# Command Handling & Persistence Rules

1. **Generic Command-First Pipeline (All Non-`GET` / Non-`OPTIONS` Operations)**
   - Every command (any mutating operation / HTTP request other than `GET` or `OPTIONS`) is split into **command intake** (steps 1–3, executed by the `ports.in` intake application service in `application`) and **asynchronous command handling** (step 4, executed by a dedicated async handler in `application`, without requiring a separate `ports.in` interface):
     1. **Domain Validation**: Validate stateless command inputs and Value Object invariants synchronously using the exact same domain validation rules (`domain.model`) before storing (plus aggregate existence/state checks when immediate `404`/`409` rejection is specified in the capability's requirements). Reject invalid commands immediately (`4xx`) without storing or publishing an event.
     2. **Persist Command First**: Persist every valid command via `ports.out` with a unique `CommandId` and `timestamp`.
     3. **Publish Event**: Immediately after persisting the command, publish a `CommandStoredEvent` via `ports.out`.
     4. **Asynchronous Handling**: Dispatch `CommandStoredEvent` asynchronously in-process via an async event bus in `adapters.out` (wired to the handler at the composition root per `.agents/rules/architecture.md`; see `.agents/rules/java-gradle.md` for Java Virtual Threads) so the handler loads aggregate(s), invokes domain behavior, persists aggregate state via `ports.out`, and publishes any business Domain Events. Handle any asynchronous step-4 failures explicitly (e.g., structured error logging and/or recording failure status as defined in the capability's spec) without silently swallowing errors or crashing the event bus.
   - Place `CommandId` and `CommandStoredEvent` in `domain.model` as explicit command-pipeline types so `ports.in` and `ports.out` can share them without depending on each other.

2. **HTTP Response Contract for Commands**
   - Every `POST`, `PUT`, `PATCH`, `DELETE` (any non-`GET` / non-`OPTIONS`) endpoint returns **`202 Accepted`** with `CommandAcceptedResponsePayload` (`commandId`, `timestamp`) when input is valid, or the corresponding **`4xx` / `5xx`** using `ErrorResponsePayload` (see `.agents/rules/openapi.md` for full schema conventions).

3. **Persistence & Testing**
   - Persist both commands and domain aggregates through `ports.out` repositories implemented in `adapters.out`.
   - Test persistence and async command handling through `ports.in` and HTTP API tests against real outbound adapters and real containerized infrastructure (zero code mocking; see `.agents/rules/testing.md` and `.agents/rules/java-gradle.md`).
   - Use eventual-consistency polling assertions (never fixed sleeps) when verifying outcomes of asynchronous command handling.
