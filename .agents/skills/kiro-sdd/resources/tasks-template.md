# Implementation Plan: <Capability Name>

Follow outside-in TDD (Red -> Green -> Refactor) through inbound boundaries (`ports.in` and, for HTTP APIs, `adapters.in.rest`; no isolated unit tests, no code mocking; use async polling assertions for async command handling; see `.agents/rules/testing.md`, `.agents/rules/project.md`, and `.agents/rules/java-gradle.md`). Mark each item `[x]` only after its tests pass.

- [ ] 1. Port contracts and test infrastructure setup
  - [ ] 1.1 Define `ports.in.<UseCase>` and `ports.out.<Repository/Client>` contracts (plus containerized infrastructure / HTTP stub test harness if external systems are required)
    - _Requirements: 1.1_
- [ ] 2. Requirement 1 behavior via `ports.in`
  - [ ] 2.1 Write failing inbound port tests against `ports.in.<UseCase>` covering EARS criteria `1.1`, `1.2`, `1.3`
    - _Requirements: 1.1, 1.2, 1.3_
  - [ ] 2.2 Implement `domain` core model, `application` service (and async command handler if mutating), and real `adapters.out` implementation to make the `ports.in` tests pass, then refactor
    - _Requirements: 1.1, 1.2, 1.3_
- [ ] 3. Requirement 2 behavior via `ports.in`
  - [ ] 3.1 Write failing inbound port tests against `ports.in.<UseCase>` covering EARS criterion `2.1`
    - _Requirements: 2.1_
  - [ ] 3.2 Implement the required `domain`, `application`, and `adapters.out` changes to pass, then refactor
    - _Requirements: 2.1_
- [ ] 4. Driving adapters (`adapters.in`) *(if applicable)*
  - [ ] 4.1 Generate OpenAPI server stubs from `<openapi-spec>`, write failing HTTP API tests, implement `adapters.in.rest` controller delegating to `ports.in`, and update `<http-examples-doc>`
    - _Requirements: 1.1_
- [ ] 5. Architecture verification
  - [ ] 5.1 Verify all `ports.in`, HTTP API (if applicable), and architecture boundary tests pass
    - _Requirements: All_
