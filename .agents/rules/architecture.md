# Architecture & Hexagonal Rules

4 top-level layers: `domain/`, `application/`, `ports/`, `adapters/`.

## Layers

- **`domain/model/`** (`domain.model`): Entities, Aggregate Roots, VOs, Domain Events, Domain Exceptions.
- **`domain/services/`** (`domain.services`): Pure stateless Domain Services (zero I/O).
- **`application/`**: Orchestration-only implementations (strict 1-to-1 per `ports.in` interface; never combine multiple `ports.in` interfaces) + dedicated async command/event handlers (no `ports.in` interface needed).
- **`ports/in/`** (`ports.in`): Driving port interfaces, commands/queries, port DTOs/results.
- **`ports/out/`** (`ports.out`): Driven SPI/repository interfaces.
- **Pagination (`ports.in` & `ports.out`)**: Every collection/list/search query (excluding single-aggregate ID lookups) must include `pageNumber` (0-based, default `0`), `pageSize` (`1`–`100`, default `20`), and a deterministic sort order.
- **`adapters/in/`** (`adapters.in`): Driving adapters (`adapters/in/rest/`, CLI, consumers) calling `ports.in`.
- **`adapters/out/`** (`adapters.out`): Driven adapters (persistence, async event bus, external clients) implementing `ports.out`.

## Cycle-Free Dependencies (Architecture-Test Enforced)

1. **`domain.model`**: Only `domain.model` + stdlib (zero I/O, no third-party libs).
2. **`domain.services`**: Only `domain.model`, `domain.services` + stdlib (zero I/O, no third-party libs).
3. **`ports.in` & `ports.out`**: Only `domain.model` + stdlib; independent of each other, `domain.services`, `application`, `adapters`, and frameworks.
4. **`application`**: Only `domain.model`, `domain.services`, `ports.in`, `ports.out` + stdlib; no `adapters` or frameworks.
5. **`adapters.in`**: Calls `ports.in` (+ exposed `domain.model` and generated REST API types); never imports `adapters.out`, `ports.out`, or concrete `application`.
6. **`adapters.out`**: Implements `ports.out`, translating external <-> `domain.model`; never imports `adapters.in`, `ports.in`, or `application`.

*(Wire concrete adapters/services and async event bus callbacks at the composition root—or via an `adapters.in` consumer—so `adapters.out` never imports `application` or `ports.in`.)*
