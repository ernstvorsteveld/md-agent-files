---
name: kotlin-gradle-bootstrap
description: >-
  Runbook for bootstrapping a new Kotlin, Gradle Kotlin DSL, and Spring Boot project using this
  repository's DDD/Hexagonal and Kiro SDD conventions. Use this skill whenever initializing or
  scaffolding a new Kotlin + Gradle project after running `init-agents`.
---

# Kotlin & Gradle Project Bootstrap Runbook

Step-by-step guide for bootstrapping a new Kotlin + Gradle Kotlin DSL + Spring Boot hexagonal project. Follow `.agents/rules/safety.md` at every step (get explicit user permission before creating/editing files or running commands, and before adding or choosing dependency/plugin versions).

## 1. Project Configuration (`project.md`)

1. Gather all project-specific choices from the user—never invent versions, package coordinates, or dependencies:
   - Toolchain & stack versions: `<language-version>` (Kotlin), `<jvm-version>`, `<build-tool-version>`, `<framework-version>`, `<build-image>`, `<runtime-image>`
   - Identity & coordinates: `<base-package>`, `<base-package-path>`, application entry point class name
   - API & docs paths (if HTTP REST API applies): `<openapi-spec>`, `<http-examples-doc>`
   - Backing infrastructure & runtime config: database image (pinned), `<db-service>`, port, volume, healthcheck, `<app-port>`, env vars
   - Project-specific approved outbound/test dependencies
2. Create `project.md` at the project root from `project.template.md` with all placeholders resolved (leave `project.template.md` unmodified).

## 2. Rule Wiring (`extras.md`) & Glossary (`docs/glossary.md`)

1. Create `extras.md` at the project root containing:
   ```markdown
   @[Kotlin & Gradle Rules](.agents/rules/kotlin-gradle.md)
   ```
   *(Never edit `AGENTS.md` directly for project-specific rule includes.)*
2. Run `update-agents` (with user permission) so `AGENTS.md` includes `kotlin-gradle.md` while keeping expanded `AGENTS.md` under ~20 KB.
3. Create `docs/glossary.md` as a Markdown table (`| Term | Definition | Notes |`) ready for Ubiquitous Language terms—never a bulleted list.

## 3. Gradle Kotlin DSL Build (`settings.gradle.kts`, `build.gradle.kts`)

1. Scaffold `settings.gradle.kts`, `build.gradle.kts`, and the Gradle wrapper (`gradlew`, `gradle/wrapper/`) matching `<build-tool-version>` in `project.md`.
2. Configure Kotlin compilation in `build.gradle.kts`:
   - `kotlin { jvmToolchain(<jvm-version>) }` (matching `<language-version>` and `<jvm-version>` in `project.md`)
   - UTF-8 encoding, `allWarningsAsErrors = true` (scoped away from generated OpenAPI sources if they emit warnings), and `-Xjsr305=strict`
3. Configure approved plugins (exact versions confirmed with the user):
   - `org.jetbrains.kotlin.jvm`
   - `org.jetbrains.kotlin.plugin.spring` (`adapters.in.rest` and composition root only)
   - `org.springframework.boot` (`bootRun` / `bootJar`)
   - `org.openapi.generator` (when HTTP REST API applies): `generatorName = "kotlin-spring"`, `interfaceOnly = true`, `outputDir = build/generated/openapi` (never `./src`), generating `src/main/kotlin` under `<base-package>.api` and `<base-package>.api.model`
4. Configure approved dependencies only:
   - Production: `kotlin-stdlib`, `spring-boot-dependencies` BOM, `spring-boot-starter-web`, `spring-boot-starter-validation`, `com.fasterxml.jackson.module:jackson-module-kotlin` (adapters only), plus approved outbound libs from `project.md`
   - Test: JUnit 5, AssertJ, ArchUnit, Testcontainers (`testcontainers-junit-jupiter` + approved modules from `project.md`), Awaitility, REST Assured, `spring-boot-starter-test` (excluding transitive Mockito—never include Mockito or MockK)

## 4. Hexagonal Layout & Composition Root

1. Create the 4-layer package structure under `src/main/kotlin/<base-package-path>/`:
   - `domain/model/` & `domain/services/` (pure Kotlin stdlib + JDK `java.time`, zero frameworks/I/O)
   - `ports/in/` & `ports/out/` (pure Kotlin stdlib + JDK `java.time`, independent of each other)
   - `application/` (pure Kotlin stdlib + JDK `java.time`, orchestration only)
   - `adapters/in/rest/` (when HTTP REST API applies) & `adapters/out/`
2. Create the `@SpringBootApplication` composition root at `<base-package>` (outside the 4 layers) for explicit `@Bean` wiring of `application` and `adapters.out` (no `@Service`, `@Component`, or `@Repository` annotations in `domain`, `ports`, `application`, or `adapters.out`).
3. Create `src/main/resources/application.properties` reading runtime settings from the environment variables declared in `project.md`.

## 5. Architecture Tests & Test Layout

1. Create test directories under `src/test/kotlin/<base-package-path>/`:
   - `architecture/` — automated ArchUnit tests enforcing hexagonal layer boundaries (allowing `kotlin..` and `org.jetbrains.annotations..` alongside `java..` in `domain`, `ports`, and `application`; keeping `adapters.out` free of `<base-package>.api..` and `org.springframework..`) and `src/test` inbound-boundary test conventions (never `allowEmptyShould(true)`)
   - `ports/in/` — location for `InboundPortTestSupport.kt` and `<InboundPortName>Test.kt`
   - `adapters/in/rest/` — location for `<ControllerName>Test.kt` (when HTTP REST API applies)
2. Do **not** write domain/feature production code or feature tests during bootstrap—follow `.agents/skills/kiro-sdd/SKILL.md` to get `.kiro/specs/<capability-name>/` approved first.

## 6. Related Skills (When Needed)

- **Containers & local backing services**: Follow `.agents/skills/docker-compose/SKILL.md` together with the `## JVM Containerization` rules in `.agents/rules/kotlin-gradle.md`.
- **HTTP REST contracts & examples**: Follow `.agents/skills/openapi-rest/SKILL.md` for `<openapi-spec>` and `<http-examples-doc>`.
- **First capability**: Follow `.agents/skills/kiro-sdd/SKILL.md` for `requirements.md` -> `design.md` -> (`<openapi-spec>`) -> `tasks.md`.

## Verification Checklist

Before finishing bootstrap, verify:

- [ ] `project.md` has no unresolved placeholders and `project.template.md` is untouched.
- [ ] `extras.md` includes `.agents/rules/kotlin-gradle.md` and `update-agents` has updated `AGENTS.md`.
- [ ] `docs/glossary.md` exists as a Markdown table.
- [ ] `build.gradle.kts` configures `kotlin { jvmToolchain(<jvm-version>) }`, `allWarningsAsErrors = true`, `-Xjsr305=strict`, approved dependencies only (Mockito/MockK excluded), and `kotlin-spring` OpenAPI output under `build/generated/openapi`.
- [ ] `@SpringBootApplication` lives at `<base-package>` outside the 4 hexagonal layers.
- [ ] `./gradlew check` (run with user permission) succeeds and architecture tests pass.
