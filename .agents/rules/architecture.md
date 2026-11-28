# Architecture & Hexagonal Rules

This project uses **Domain-Driven Design (DDD)** with a **Hexagonal Architecture (Ports & Adapters)**. For Java 27 / Gradle base package paths and ArchUnit enforcement, see `.agents/rules/java-gradle.md`.

## Directory & Layer Structure

All production code is organized into 4 top-level directories/layers (`domain/`, `application/`, `ports/`, `adapters/`):

- **`domain/`**
  - **`domain/model/`** (`domain.model`): Domain core types — Entities, Aggregate Roots, Value Objects, Domain Events, and Domain Exceptions.
  - **`domain/services/`** (`domain.services`): Pure Domain Services (stateless domain logic spanning multiple aggregates/value objects; zero I/O).
- **`application/`**: Application services / use-case implementations and dedicated async command/event handlers that coordinate `domain.model`, `domain.services`, and `ports.out` (orchestration only — zero business rules). Every use-case or query interface in `ports.in` must have its own separate implementation class in `application` (1-to-1; never combine multiple `ports.in` interfaces into one class). Dedicated async command handlers (see `.agents/rules/command-handling.md`) also live in `application` and do not require a separate `ports.in` interface.
- **`ports/`**
  - **`ports/in/`** (`ports.in`): Driving (inbound) port interfaces, command/query inputs, and port-level DTOs/results. Every collection/list/search query (excluding single-aggregate lookups by ID) must always contain `pageNumber` (0-based, default `0`) and `pageSize` (default `20`) parameters.
  - **`ports/out/`** (`ports.out`): Driven (outbound) SPI/repository interfaces. Every collection/list/search query (excluding single-aggregate lookups by ID) must always contain `pageNumber` (0-based, default `0`) and `pageSize` (default `20`) parameters.
- **`adapters/`**
  - **`adapters/in/`** (`adapters.in`): Driving adapters (e.g., `adapters/in/rest/` for HTTP, CLI, messaging consumers) that invoke `ports.in`.
  - **`adapters/out/`** (`adapters.out`): Driven adapters (e.g., persistence, async event bus, external clients) that implement `ports.out`.

## Dependency Rules (Cycle-Free & Architecture-Test Enforced)

1. **`domain` core** (`domain.model` and `domain.services`):
   - `domain.model` depends **only on `domain.model` and the language standard library** (zero I/O; never depends on `domain.services`, `application`, `ports`, `adapters`, or third-party libraries).
   - `domain.services` depends **only on `domain.model`, `domain.services`, and the language standard library** (zero I/O; never depends on `application`, `ports`, `adapters`, or third-party libraries).
2. **`ports.in` and `ports.out`**:
   - May depend **only on `domain.model` and the language standard library**.
   - Must never import `domain.services`, `application`, `adapters`, or third-party frameworks.
   - `ports.in` and `ports.out` should not depend on each other.
3. **`application`**:
   - Implements `ports.in` (and houses dedicated async command/event handlers) and orchestrates `domain` core (`domain.model`, `domain.services`) and `ports.out` (orchestration only — zero business rules).
   - Must never import `adapters` or third-party frameworks.
4. **`adapters.in`**:
   - Calls `ports.in` (and uses `domain.model` types exposed by port contracts, plus generated API contract types in REST adapters per `.agents/rules/openapi.md`).
   - Must never depend on `adapters.out`, `ports.out`, or `application` concrete classes.
5. **`adapters.out`**:
   - Implements `ports.out` and translates between external representations and `domain.model` types.
   - Must never depend on `adapters.in`, `ports.in`, or `application`.

*(Composition/wiring of concrete `adapters.in`, `application`, and `adapters.out` belongs at the outermost application entry point, outside the domain core and ports. In particular, the async event bus in `adapters.out` must dispatch to handlers via a callback/subscriber registered at the composition root—or an `adapters.in` consumer—so `adapters.out` never imports `application` or `ports.in`.)*

## DDD Alignment

All strategic and tactical Domain-Driven Design rules (Ubiquitous Language, Aggregates, Entities, Value Objects, Domain Events, Repositories, and anti-patterns) are defined in `.agents/rules/ddd.md`.
