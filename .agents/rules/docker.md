# Docker & Compose Rules

Keep all containerization files (`Dockerfile`, `.dockerignore`, `compose.yaml`) at the project root, completely separate from `src/`. For project-specific backing services, ports, volumes, and runtime environment variables, see `.agents/rules/project.md`. For Java 27 / Gradle / JVM image and entrypoint specifics, see `.agents/rules/java-gradle.md`.

## `Dockerfile`

- **Multi-stage build**:
  - Build stage uses a pinned build-toolchain image to produce the runnable artifact.
  - Runtime stage uses a minimal pinned runtime image (never ship build toolchains, build caches, or source code in the final image).
- **Layer caching & `.dockerignore`**:
  - Copy build descriptor/dependency files before `src/` so dependency layers stay cached.
  - Maintain a `.dockerignore` excluding build output/cache directories, `.git/`, `.agents/`, `.kiro/`, and IDE files.
- **Non-root user**: Create and switch to a dedicated non-root user (`USER app`) in the runtime stage.
- **Exec-form `ENTRYPOINT`**: Use exec form so `SIGTERM` reaches the application process directly for graceful shutdown.
- **Externalized config only**: Never bake secrets or environment-specific settings into the image; pass runtime settings (defined in `.agents/rules/project.md`) via environment variables.

## `compose.yaml` (Docker Compose)

- **Modern Compose spec**: Use `compose.yaml` with no deprecated top-level `version:` key.
- **Pinned image versions**: Pin every infrastructure image to an explicit version matching integration tests (never `:latest`; see `.agents/rules/project.md`).
- **Healthchecks & startup ordering**: Define `healthcheck` on backing services and configure `depends_on` with `condition: service_healthy`.
- **Named volumes**: Persist local infrastructure data in named volumes so state survives restarts and can be reset cleanly with `docker compose down -v`.
- **Local developer workflow**: Support both `docker compose up --build` (full stack) and `docker compose up <db-service>` (backing infrastructure exposed locally for inspection or local app runs).
