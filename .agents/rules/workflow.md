# Workflow Rules

## Development Order

1. **Spec first**: Get explicit user approval for `.kiro/specs/<capability-name>/` in order: `requirements.md` -> `design.md` -> (`<openapi-spec>` if HTTP REST API) -> `tasks.md`. Never write tests or code beforehand.
2. **TDD (Red)**: Write failing tests against `ports.in` mapped 1-to-1 to approved EARS criteria. For HTTP REST APIs, generate server stubs outside `./src` first, then write failing `adapters.in.rest` HTTP API tests.
3. **Implement & Refactor (Green -> Refactor)**: Implement minimal code (including `adapters.in.rest` controllers delegating to `ports.in` and `<http-examples-doc>` updates for HTTP APIs) until all `ports.in`, HTTP API, and architecture tests pass, refactor, then check off `[x]` in `tasks.md`.

## Change Control

- **Dependencies**: Never add, remove, or change plugin/library versions without explaining why and getting explicit approval.
- **Strict scope**: Do only what is asked; never invent or add unsolicited features/details without asking. Keep specs, files, and responses concise.
