# Docker & Compose Rules

Keep `Dockerfile`, `.dockerignore`, and `compose.yaml` at the project root, outside `src/`.

## `Dockerfile`

- **Multi-stage**: Pinned build-toolchain image -> minimal pinned runtime image (no toolchains, caches, or source).
- **Caching & `.dockerignore`**: Copy build/dependency descriptors before `src/`; exclude build/cache dirs, `.git/`, `.agents/`, `.kiro/`, and IDE files.
- **Non-root & signals**: Switch to non-root `USER app`; use exec-form `ENTRYPOINT` for `SIGTERM` handling.
- **Config**: Pass runtime config via env vars; never bake secrets or env-specific settings.

## `compose.yaml`

- Modern spec (no top-level `version:`), explicit pinned image versions matching tests (never `:latest`).
- Define `healthcheck` on backing services and `depends_on: { condition: service_healthy }`.
- Use named volumes (`docker compose down -v` resets state); support `docker compose up --build` and `docker compose up <db-service>`.
