# Command Handling & Persistence Rules

1. **Command-First Pipeline (All Mutating / Non-`GET`, Non-`OPTIONS` Operations)**
   Split every command into **intake** (steps 1–3, `ports.in` service in `application`) and **async handling** (step 4, dedicated async handler in `application` without a `ports.in` interface):
   1. **Validate**: Synchronously validate inputs and VO invariants via `domain.model` (plus aggregate existence/state checks if immediate `404`/`409` is specified). Reject invalid commands immediately (`4xx`) without storing or publishing.
   2. **Persist**: Store every valid command via `ports.out` with unique `CommandId` and `timestamp`.
   3. **Publish**: Immediately publish `CommandStoredEvent` via `ports.out`.
   4. **Handle Async**: Dispatch `CommandStoredEvent` in-process via an `adapters.out` async event bus (wired at composition root); handler loads aggregate(s), invokes domain behavior, persists state via `ports.out`, and publishes business Domain Events. Handle failures explicitly (structured logging and/or failure status per spec) without swallowing errors or crashing the bus.
   - Keep `CommandId` and `CommandStoredEvent` in `domain.model` so `ports.in`/`ports.out` share them without coupling.
2. **HTTP & Persistence**: Non-`GET`/non-`OPTIONS` endpoints follow `openapi.md` (`202 Accepted` / `ErrorResponsePayload`). Persist commands and aggregates via `ports.out`/`adapters.out`; verify via `ports.in`/HTTP tests with eventual-consistency polling (`testing.md`).
