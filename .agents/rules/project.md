# Project Configuration

All project-specific coordinates, paths, backing services, and dependencies live in this file. When reusing `.agents/` in another project, customize only this file.

## Identity & Package Coordinates

- **Base package (`<base-package>`)**: `com.sternitc.task`
- **Base package path (`<base-package-path>`)**: `com/sternitc/task`
- **Application entry point**: `com.sternitc.task.TaskApplication`
- **Generated OpenAPI packages**:
  - `com.sternitc.task.api` (API interfaces)
  - `com.sternitc.task.api.model` (request/response DTOs)

## API & Documentation Paths

- **OpenAPI specification (`<openapi-spec>`)**: `src/api/task-api.yaml`
- **HTTP `curl` examples (`<http-examples-doc>`)**: `docs/create-task.md`

## Backing Infrastructure & Runtime Config

- **Primary database**: MongoDB (`mongo:8.0`, pinned to match integration tests)
- **Compose database service (`<db-service>`)**: `mongo`
  - Port: `localhost:27017`
  - Named volume: `mongo-data:/data/db`
  - Healthcheck: `mongosh --eval "db.adminCommand('ping')"`
- **Application port**: `localhost:8080`
- **Runtime environment variables**: `SERVER_PORT`, `TASK_MONGODB_URI`, `TASK_MONGODB_DATABASE`

## Project-Specific Approved Dependencies

*(Supplements the stack defaults in `.agents/rules/java-gradle.md`; do not add or change without explicit approval per `.agents/rules/workflow.md`.)*

- **Production (`adapters.out` only)**: `org.mongodb:mongodb-driver-sync`
- **Test only**: `testcontainers-mongodb`
