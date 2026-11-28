# OpenAPI & REST Adapter Rules

For project-specific API paths (`<openapi-spec>`, `<http-examples-doc>`), see `.agents/rules/project.md`. For Java/Spring OpenAPI code generation (`org.openapi.generator`, generated packages, and controller paths), see `.agents/rules/java-gradle.md`.

- **Contract-First OpenAPI**: HTTP REST APIs are specified in `<openapi-spec>` (OpenAPI 3.x).
- **Payload Naming Convention**:
  - Every request payload schema must end with `RequestPayload` (e.g., `CreateTaskRequestPayload`, `UpdateTaskRequestPayload`).
  - Every response payload schema must end with `ResponsePayload` (e.g., `TaskResponsePayload`, `ErrorResponsePayload`).
  - Collection/array responses must never be raw arrays: wrap them in a plural-named schema ending with `ResponsePayload` (e.g., `TasksResponsePayload`) that contains the resulting objects, the query parameters used, and the number of objects returned in the payload (`count`).
  - All error responses across all endpoints must use the uniform `ErrorResponsePayload` schema containing an `errors` list where each item has `errorCode`, `timestamp` (`date-time`), and `errorDescription`.
- **Command HTTP Responses (All Non-`GET` / Non-`OPTIONS` Endpoints)**:
  - All `POST`, `PUT`, `PATCH`, and `DELETE` endpoints must return `202 Accepted` with `CommandAcceptedResponsePayload` (`commandId`, `timestamp`) for valid input, or `4xx` / `5xx` with `ErrorResponsePayload` (see `.agents/rules/command-handling.md`).
- **Generated Server Stubs Outside `./src`**:
  - Generate server stub interfaces and transport DTOs from the OpenAPI spec into the build output directory (never under `./src`).
- **Driving Adapter Implementation (`adapters.in`)**:
  - Hand-written REST controllers live in `adapters.in.rest` and implement the generated API interfaces.
  - Controllers act as an Anti-Corruption Layer (ACL): translate between generated REST DTOs and `domain.model` / `ports.in` commands & queries, then delegate to `ports.in`.
- **Strict Isolation**:
  - Generated OpenAPI types and web framework types are restricted to `adapters.in.rest` and the composition root (see `.agents/rules/architecture.md` and `.agents/rules/java-gradle.md`).
- **HTTP `curl` Examples (`<http-examples-doc>`)**:
  - Maintain all `curl` statements for the project's HTTP endpoints in `<http-examples-doc>` (defined in `.agents/rules/project.md`).
  - Whenever an HTTP endpoint or payload is added or modified in `<openapi-spec>`, add or update its corresponding `curl` statement in `<http-examples-doc>`.
