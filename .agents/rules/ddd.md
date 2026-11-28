# Domain-Driven Design (DDD) Rules

All domain modeling under `domain` and port design under `ports` must follow these strategic and tactical DDD principles. For Java 27 type-modeling idioms (`record`s, compact constructors, `equals`/`hashCode`, `java.time`), see `.agents/rules/java-gradle.md`.

## Strategic Design

- **Ubiquitous Language**: Use the exact domain terminology agreed upon in `.kiro/specs/` consistently across modules/packages, types, methods, commands, queries, events, and tests. Avoid generic technical names (`Manager`, `Helper`, `Processor`, `ServiceImpl`, `Data`, `DTO`) inside `domain` and `ports`.
- **Bounded Context Integrity & Anti-Corruption Layer (ACL)**: Keep external APIs, messaging schemas, and persistence models strictly inside `adapters`. Always translate between external representations and domain types at the adapter boundary so foreign concepts never leak into `domain` or `ports`.

## Tactical Building Blocks (`domain` Core)

- **Aggregates & Aggregate Roots**
  - An Aggregate is a **transactional consistency boundary**; keep aggregates small and cohesive, grouping only what must remain immediately consistent together.
  - External callers (`application`, `ports.out` repositories, adapters) must reference and mutate an aggregate **exclusively through its Aggregate Root**.
  - Reference other aggregates **by typed Identity Value Object only** (e.g., `ProjectId`), never by direct object reference to another Aggregate Root.
  - Prefer modifying **one aggregate per use-case transaction**; coordinate cross-aggregate side effects through Domain Events.

- **Entities**
  - Defined by a **typed Identity** (Value Object), not by mutable attributes; equality must be based on identity.
  - Enforce invariants on every state transition through intention-revealing domain methods (`complete(...)`, `assignTo(...)`); never expose public setters or mutable internal collections.

- **Value Objects**
  - Model as immutable, self-validating types with structural equality.
  - Enforce invariants eagerly upon construction so invalid Value Objects cannot exist.
  - Prefer Value Objects over Entities whenever continuity of identity is not required, and place cohesive domain calculations/rules directly on them.

- **Domain Services**
  - Use only for stateless domain rules or policies that naturally span multiple aggregates or value objects and do not belong on a single entity or value object.
  - Must stay pure `domain` core (zero I/O, zero calls to `ports.out`).

- **Domain Events**
  - Model as immutable types named in the **past tense** (e.g., `TaskCreated`, `TaskCompleted`) carrying typed Value Objects and an explicit occurrence timestamp.
  - Represent meaningful business facts that occurred within the domain (with `CommandStoredEvent` in `.agents/rules/command-handling.md` as the sole explicit pipeline event exception).

- **Factories & Reconstitution**
  - Use expressive static creation methods (`create(...)`) when creation enforces domain rules or raises initial Domain Events.
  - Provide a dedicated reconstitution path (`reconstitute(...)`) for restoring persisted state without re-emitting creation events.

- **Specifications & Policies**
  - Express complex domain eligibility, validation, or transition rules as explicit policy or specification types in `domain` core rather than scattering nested conditionals across callers.

## Repositories & Application Layer Boundary

- **Repository per Aggregate Root (`ports.out`)**: Define repository interfaces only for Aggregate Roots, using domain collection terminology (`save`, `findById`, etc.). Never expose SQL, ORM, or transport abstractions in `ports.out`.
- **Thin Application Services (`application`)**: Follow the 1-to-1 `ports.in` -> `application` rule (see `.agents/rules/architecture.md`). Command intake services validate via `domain.model`, persist the command, and publish `CommandStoredEvent` (see `.agents/rules/command-handling.md`); async command handlers and queries orchestrate a single operation (load aggregate(s) via `ports.out` -> invoke domain behavior -> persist via `ports.out` -> publish business domain events). Keep business rules and invariant checks out of `application`.

## DDD Anti-Patterns to Reject

- **Anemic Domain Model**: Data-only entities with getters/setters while business rules live in `application` or adapters.
- **God Aggregates**: Overly large aggregates or unbounded child collections loaded as a single consistency boundary.
- **Cross-Aggregate Object References**: Holding direct references to another Aggregate Root instead of its typed ID.
- **Bypassing the Aggregate Root**: Directly mutating or persisting child entities outside their root.
- **Framework / Persistence Leakage**: Placing database, JSON, HTTP, or DI annotations or types in `domain` or `ports`.
