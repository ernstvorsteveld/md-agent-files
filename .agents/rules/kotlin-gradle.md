# Kotlin & Gradle Rules

Kotlin/Gradle/Spring/ArchUnit/JVM conventions implementing `architecture.md`, `openapi.md`, `testing.md`, and `docker.md` (with project-specific coordinates and versions in `project.md`).

## Build, Dependencies & Packages

- **Gradle Kotlin DSL** (`build.gradle.kts`, `settings.gradle.kts`), **Kotlin `<language-version>` on JVM `<jvm-version>`** (`kotlin { jvmToolchain(<jvm-version>) }`, declared in `project.md`), UTF-8, `allWarningsAsErrors = true` (scope away from generated OpenAPI code if it emits warnings), `-Xjsr305=strict`.
- **Approved Stack** (never add/change without explicit approval):
  - Plugins: `org.jetbrains.kotlin.jvm`, `org.jetbrains.kotlin.plugin.spring` (`adapters.in.rest` and composition root only), `org.openapi.generator` (`outputDir = build/generated/openapi`), `org.springframework.boot` (`bootRun`/`bootJar`).
  - Prod (`adapters` only; `domain`/`ports`/`application` stay pure Kotlin stdlib + JDK `java.time`): `kotlin-stdlib`, `spring-boot-dependencies` BOM, `spring-boot-starter-web`, `spring-boot-starter-validation`, `com.fasterxml.jackson.module:jackson-module-kotlin` (adapters only), + project outbound libs from `project.md`.
  - Test: JUnit 5, AssertJ, ArchUnit, Testcontainers (`testcontainers-junit-jupiter` + project modules), Awaitility, REST Assured, `spring-boot-starter-test` (`@SpringBootTest` only; exclude transitive Mockito; never Mockito or MockK). Optional after asking: extra Testcontainers modules (e.g., Kafka), WireMock.
- **Packages**: `src/main/kotlin/<base-package-path>/` with `.domain.model`, `.domain.services`, `.application`, `.ports.in`, `.ports.out`, `.adapters.in` (e.g., `.rest`), `.adapters.out`.

## Kotlin Modeling, Safety & Idioms

- **Types**: Wrap IDs/concepts in `@JvmInline value class` (`TaskId`, `TaskTitle`) or immutable `data class` VOs; no raw `String`/`UUID`/`Long` across domain/ports. Model Entities as regular `class` (never `data class`) with `equals`/`hashCode` strictly on typed Identity VO; no public `var` or setters; expose read-only `val` and immutable collections.
- **Immutability**: Prefer `val`, immutable `data class`, `@JvmInline value class`, and `sealed interface`/`sealed class` for VOs, Commands, Queries, and Domain Events (with `Instant`); defensively copy incoming collections (`.toList()`, `.toSet()`, `.toMap()` or `List.copyOf`/`Set.copyOf`/`Map.copyOf`).
- **Determinism & Purity**: Never call `Instant.now()`, `LocalDate.now()`, `ZonedDateTime.now()`, or `UUID.randomUUID()` in `domain` core (pass `Clock`/timestamps/IDs). No reflection or Spring/Jackson/persistence annotations in `domain`, `ports`, or `application`.
- **Nulls & Errors**: Prefer non-null types; use nullable `T?` only for optional lookups (instead of `Optional<T>`); never use `!!`. Validate eagerly in `init` (`require(...)` or expressive domain exceptions). Model domain outcomes with `sealed` hierarchies or unchecked `RuntimeException` subclasses; never swallow exceptions or broad `catch (e: Exception)` in `domain`/`ports`.
- **Kotlin Idioms**: Exhaustive `when` without `else` over `sealed`/`enum class`; `java.time` only (no `Date`/`Calendar`); no wildcard imports (static test helpers excepted if noisy); explicit return types on public functions/properties in `domain`/`ports`; KDoc only on public ports and non-obvious invariants.
- **Concurrency (Adapters Only)**: Prefer Virtual Threads (`Executors.newVirtualThreadPerTaskExecutor()`) and `ReentrantLock` (or Kotlin Coroutines if approved) over unmanaged pools or `synchronized` around blocking I/O (including async event bus).

## OpenAPI Codegen & Spring Boot

- Generate Kotlin Spring stubs (`generatorName = "kotlin-spring"`, `interfaceOnly = true`) from `<openapi-spec>` with `outputDir = build/generated/openapi` (producing `src/main/kotlin` under `<base-package>.api` and `<base-package>.api.model`). Controllers live in `src/main/kotlin/<base-package-path>/adapters/in/rest/`.
- **Composition Root**: `@SpringBootApplication` at `<base-package>` (outside the 4 layers). Wire `application` and `adapters.out` explicitly via `@Bean`; never use `@Service`/`@Component`/`@Repository` in `domain`/`ports`/`application`/`adapters.out`. For `adapters.in.rest`, use either `@RestController` (injecting `@Bean` `ports.in`) or `@Bean`—never both.
- **Isolation & Runtime**: `<base-package>.api..` and `org.springframework..` allowed only in `adapters.in.rest` and composition root. Config in `src/main/resources/application.properties` (overridable via env vars/CLI). Run `./gradlew bootRun`, package `./gradlew bootJar`.

## Testing Stack & ArchUnit

- `src/test/kotlin/<base-package-path>/ports/in/<InboundPortName>Test.kt` (`InboundPortTestSupport.kt` with shared Testcontainers/wiring + per-test DB isolation), `adapters/in/rest/<ControllerName>Test.kt` (REST Assured + `@SpringBootTest(webEnvironment = RANDOM_PORT)`), `architecture/`, and optional `domain/.../*Test.kt` *only* for approved complex pure domain logic (pure Kotlin/JDK, zero mocks/adapters/Spring).
- Map EARS 1-to-1 with JUnit 5 (`@Nested`, `@DisplayName`), AssertJ, Awaitility (never `Thread.sleep(...)`); zero Mockito/MockK/fakes.
- **ArchUnit**: Enforce hexagonal dependencies (allowing `kotlin..` and `org.jetbrains.annotations..` alongside `java..` in `domain`, `ports`, and `application`; keeping `adapters.out` free of `<base-package>.api..` and `org.springframework..`) and `src/test` rules (behavioral tests in `ports.in..`/`adapters.in.rest..`, plus `domain..` only for approved complex pure domain logic free of adapters/Spring/mocks; architecture tests in `architecture..`; matching `<InboundPortName>Test` & `<ControllerName>Test`; no direct domain behavior calls from `ports.in..`; never `allowEmptyShould(true)`).

## JVM Containerization

- Multi-stage `Dockerfile`: pinned `<build-image>` JDK build (`./gradlew bootJar --no-daemon`) + minimal pinned `<runtime-image>` JRE runtime (matching `<jvm-version>` in `project.md`).
- Copy `gradlew`, `gradle/`, `build.gradle.kts`, `settings.gradle.kts` before `src/`; exclude `build/` and `.gradle/` in `.dockerignore`.
- `ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75.0", "-jar", "/app/app.jar"]`. Local run: `./gradlew bootRun` against `docker compose up <db-service>`.
