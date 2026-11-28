# Domain-Driven Design (DDD) Rules

## Strategic

- **Ubiquitous Language**: Use terminology from `docs/glossary.md` and `.kiro/specs/` consistently across packages, types, methods, commands, queries, events, and tests. Avoid technical names (`Manager`, `Helper`, `Processor`, `ServiceImpl`, `Data`, `DTO`) in `domain`/`ports`.
- **ACL**: Keep external API, messaging, and persistence models strictly in `adapters`, translating at boundaries.

## Tactical (`domain` Core)

- **Aggregates**: Small transactional boundaries. Callers reference/mutate exclusively via the Aggregate Root; reference other aggregates only by typed Identity VO (`ProjectId`). Prefer one aggregate per transaction; coordinate cross-aggregate effects via Domain Events.
- **Entities**: Typed Identity VO with identity-based equality; mutate via intention-revealing methods (`complete(...)`, `assignTo(...)`); no public setters or mutable collections.
- **Value Objects**: Immutable, self-validating, structural equality; enforce invariants eagerly. Prefer VOs when identity isn't needed; put cohesive rules on them.
- **Domain Services**: Stateless pure rules spanning multiple aggregates/VOs; zero I/O or `ports.out` calls.
- **Domain Events**: Immutable, past-tense (`TaskCreated`, `TaskCompleted`) with typed VOs and timestamp (`CommandStoredEvent` is the sole pipeline event exception).
- **Factories / Reconstitution**: Static `create(...)` enforces creation rules/events; `reconstitute(...)` restores persisted state without re-emitting creation events.
- **Specifications / Policies**: Model complex eligibility/validation/transition rules explicitly in `domain` core.

## Repositories, Application & Anti-Patterns

- **Repositories (`ports.out`)**: Aggregate Roots only (`save`, `findById`, etc.; command persistence is the sole pipeline exception); zero SQL/ORM/transport types.
- **Thin `application`**: 1-to-1 `ports.in` -> `application`; zero business rules (intake validates via `domain.model` plus optional existence/state lookup when `404`/`409` is specified, persists command, publishes `CommandStoredEvent`; async handlers/queries orchestrate load -> domain -> persist -> publish).
- **Reject**: Anemic Domain Models, God Aggregates, Cross-Aggregate Object References, Bypassing Aggregate Root, Framework/Persistence Leakage in `domain`/`ports`/`application`.
