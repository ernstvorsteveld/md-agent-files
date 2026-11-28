# Project Configuration

*(Copy or rename this file to `project.md` in your project root and replace the placeholders below with your project-specific choices.)*

All project-specific coordinates, paths, backing services, and dependencies live in `project.md`.

## Language & Stack

- **Language & Toolchain**: '<name of language and toolchain>'

'<agent file of choice>'

## Identity & Package Coordinates

- **Base package (`<base-package>`)**: `<com.example.myproject>`
- **Base package path (`<base-package-path>`)**: `<com/example/myproject>`
- **Application entry point**: `<com.example.myproject.MyProjectApplication>`
- **Generated OpenAPI packages** *(derived from `<base-package>`)*:
  - `<base-package>.api` (API interfaces)
  - `<base-package>.api.model` (request/response DTOs)

## API & Documentation Paths

- **OpenAPI specification (`<openapi-spec>`)**: `<src/api/project-api.yaml>`
- **HTTP `curl` examples (`<http-examples-doc>`)**: `<docs/api-examples.md>`

## Backing Infrastructure & Runtime Config

- **Primary database**: `<database-name>` (`<image:pinned-version>`, pinned to match integration tests)
- **Compose database service (`<db-service>`)**: `<db-service-name>`
  - Port: `localhost:<db-port>`
  - Named volume: `<db-volume>:/<data-path>`
  - Healthcheck: `<healthcheck-command>`
- **Application port**: `localhost:<app-port>`
- **Runtime environment variables**: `<SERVER_PORT>`, `<DB_URI>`, `<DB_NAME>`

## Project-Specific Approved Dependencies

*(Supplements the approved stack defaults; do not add or change without explicit approval.)*

- **Production (`adapters.out` only)**: `<group:artifact>`
- **Test only**: `<testcontainers-module>`
