---
name: docker-compose
description: >-
  Guide for authoring and maintaining `Dockerfile`, `.dockerignore`, and `compose.yaml`.
  Use this skill whenever creating, editing, debugging, or reviewing container builds,
  Dockerfiles, `.dockerignore`, or Docker Compose setups.
---

# Docker & Compose Runbook

Language-agnostic rules for containerizing the application and running local backing services. Combine this skill with project-specific coordinates/images from `project.md` and any active stack-specific rules.

## File Placement

Keep `Dockerfile`, `.dockerignore`, and `compose.yaml` at the project root, outside `src/`.

## `Dockerfile`

- **Multi-stage**: Use a pinned build-toolchain image (`<build-image>` from `project.md`) to build artifacts, then copy only the runtime artifact into a minimal pinned runtime image (`<runtime-image>` from `project.md`) with no toolchains, caches, or source code.
- **Layer caching**: Copy build/dependency descriptors before `src/` so dependency resolution is cached across source-only changes.
- **Non-root & signals**: Create and switch to a non-root `USER app`; use exec-form `ENTRYPOINT [...]` so the process receives `SIGTERM` directly.
- **Configuration**: Pass runtime config via environment variables (declared in `project.md`); never bake secrets or environment-specific settings into the image.

## `.dockerignore`

- Start from [dockerignore-template](./resources/dockerignore-template).
- Exclude build/cache directories (per the active stack rules), `.git/`, `.agents/`, `.kiro/`, and IDE/OS files so the build context stays small and clean.

## `compose.yaml`

- Use the modern Compose specification (no top-level `version:` key).
- Pin explicit image versions matching integration tests—never use `:latest`.
- Define a `healthcheck` on every backing service and wire dependent services with `depends_on: { condition: service_healthy }`.
- Use named volumes (matching `project.md`) so `docker compose down -v` cleanly resets state.
- Support both full-stack runs (`docker compose up --build`) and backing-service-only runs (`docker compose up <db-service>`) for local development.

## Verification Checklist

Before finishing changes to container files, verify:

- [ ] `Dockerfile`, `.dockerignore`, and `compose.yaml` live at the project root (outside `src/`).
- [ ] All base and service image tags are explicitly pinned (no `:latest`) and match `project.md` / tests.
- [ ] `Dockerfile` is multi-stage, copies dependency descriptors before `src/`, switches to non-root `USER app`, and uses exec-form `ENTRYPOINT`.
- [ ] No secrets or environment-specific settings are hardcoded.
- [ ] `.dockerignore` excludes `.git/`, `.agents/`, `.kiro/`, IDE files, and stack build/cache directories.
- [ ] `compose.yaml` omits `version:`, defines `healthcheck` + `depends_on: { condition: service_healthy }`, and uses named volumes.
