---
name: java-gradle-bootstrap
description: >-
  Runbook for bootstrapping a new Java, Gradle Kotlin DSL, and Spring Boot project using this
  repository's DDD/Hexagonal and Kiro SDD conventions. Use this skill whenever initializing or
  scaffolding a new Java + Gradle project after running `init-agents`.
---

# Java & Gradle Project Bootstrap Runbook

Step-by-step guide for bootstrapping a new Java + Gradle Kotlin DSL + Spring Boot hexagonal project. Follow `.agents/rules/safety.md` at every step (get explicit user permission before creating/editing files or running commands, and before adding or choosing dependency/plugin versions).

## 1. Project Configuration (`project.md`)

1. Gather all project-specific choices from the user—never invent versions, package coordinates, or dependencies:
   - Toolchain & stack versions: `<jvm-version>`, `<build-tool-version>`, `<framework-version>`, `<build-image>`, `<runtime-image>`
   - Identity & coordinates: `<base-package>`, `<base-package-path>`, application entry point class name
   - API & docs paths (if HTTP REST API applies): `<openapi-spec>`, `<http-examples-doc>`
   - Backing infrastructure & runtime config: database image (pinned), `<db-service>`, port, volume, healthcheck, `<app-port>`, env vars
   - Project-specific approved outbound/test dependencies
2. Create `project.md` at the project root from `project.template.md` with all placeholders resolved (leave `project.template.md` unmodified).

## 2. Rule Wiring (`extras.md`) & Glossary (`docs/glossary.md`)

1. Create `extras.md` at the project root containing:
   ```markdown
   @[Java & Gradle Rules](.agents/rules/java-gradle.md)
   ```
   *(Never edit `AGENTS.md` directly for project-specific rule includes.)*
2. Run `update-agents` (with user permission) so `AGENTS.md` includes `java-gradle.md` while keeping expanded `AGENTS.md` under ~20 KB.
3. Create `docs/glossary.md` as a Markdown table (`| Term | Definition | Notes |`) ready for Ubiquitous Language terms—never a bulleted list.

## 3. Gradle Kotlin DSL Build (`settings.gradle.kts`, `build.gradle.kts`)

1. Scaffold `settings.gradle.kts`, `build.gradle.kts`, and the Gradle wrapper (`gradlew`, `gradle/wrapper/`) matching `<build-tool-version>` in `project.md`.
2. Configure Java compilation in `build.gradle.kts`:
   - `JavaLanguageVersion.of(<jvm-version>)`
   - UTF-8 encoding, `-Xlint:all`, `-Werror` (scoped away from generated OpenAPI sources if they emit warnings), and `-parameters`
3. Configure approved plugins (exact versions confirmed with the user):
   - `org.springframework.boot` (`bootRun` / `bootJar`)
   - `org.openapi.generator` (when HTTP REST API applies): `interfaceOnly = true`, `outputDir = build/generated/openapi` (never `./src`), generating `<base-package>.api` and `<base-package>.api.model`
4. Configure approved dependencies only:
   - Production: `spring-boot-dependencies` BOM, `spring-boot-starter-web`, `spring-boot-starter-validation`, plus approved outbound libs from `project.md`
   - Test: JUnit 5, AssertJ, ArchUnit, Testcontainers (`testcontainers-junit-jupiter` + approved modules from `project.md`), Awaitility, REST Assured, `spring-boot-starter-test` (excluding transitive Mockito—never include Mockito)

## 4. Hexagonal Layout & Composition Root

1. Create the 4-layer package structure under `src/main/java/<base-package-path>/`:
   - `domain/model/` & `domain/services/` (pure JDK `<jvm-version>`, zero frameworks/I/O)
   - `ports/in/` & `ports/out/` (pure JDK `<jvm-version>`, independent of each other)
   - `application/` (pure JDK `<jvm-version>`, orchestration only)
   - `adapters/in/rest/` (when HTTP REST API applies) & `adapters/out/`
2. Create the `@SpringBootApplication` composition root at `<base-package>` (outside the 4 layers) for explicit `@Bean` wiring of `application` and `adapters.out` (no `@Service`, `@Component`, or `@Repository` annotations in `domain`, `ports`, `application`, or `adapters.out`).
3. Create `src/main/resources/application.properties` reading runtime settings from the environment variables declared in `project.md`.

## 5. Architecture Tests & Test Layout

1. Create test directories under `src/test/java/<base-package-path>/`:
   - `architecture/` — automated ArchUnit tests enforcing hexagonal layer boundaries, pure JDK isolation in `domain`/`ports`/`application`, `adapters.out` free of `<base-package>.api..` and `org.springframework..`, and `src/test` inbound-boundary test conventions (never `allowEmptyShould(true)`)
   - `ports/in/` — location for `InboundPortTestSupport.java` and `<InboundPortName>Test.java`
   - `adapters/in/rest/` — location for `<ControllerName>Test.java` (when HTTP REST API applies)
2. Do **not** write domain/feature production code or feature tests during bootstrap—follow `.agents/skills/kiro-sdd/SKILL.md` to get `.kiro/specs/<capability-name>/` approved first.

## 6. Related Skills (When Needed)

- **Containers & local backing services**: Follow `.agents/skills/docker-compose/SKILL.md` together with the `## JVM Containerization` rules in `.agents/rules/java-gradle.md`.
- **HTTP REST contracts & examples**: Follow `.agents/skills/openapi-rest/SKILL.md` for `<openapi-spec>` and `<http-examples-doc>`.
- **First capability**: Follow `.agents/skills/kiro-sdd/SKILL.md` for `requirements.md` -> `design.md` -> (`<openapi-spec>`) -> `tasks.md`.

## Verification Checklist

Before finishing bootstrap, verify:

- [ ] `project.md` has no unresolved placeholders and `project.template.md` is untouched.
- [ ] `extras.md` includes `.agents/rules/java-gradle.md` and `update-agents` has updated `AGENTS.md`.
- [ ] `docs/glossary.md` exists as a Markdown table.
- [ ] `build.gradle.kts` configures `<jvm-version>`, `-Xlint:all`, `-Werror`, `-parameters`, approved dependencies only (Mockito excluded), and OpenAPI output under `build/generated/openapi`.
- [ ] `@SpringBootApplication` lives at `<base-package>` outside the 4 hexagonal layers.
- [ ] `./gradlew check` (run with user permission) succeeds and architecture tests pass.
