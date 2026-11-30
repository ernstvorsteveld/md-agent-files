# Java & Gradle Rules

Java/Gradle/Spring/ArchUnit/JVM conventions implementing `architecture.md`, `openapi.md`, `testing.md`, and `docker.md` (with project-specific coordinates and versions in `project.md`).

## Build, Dependencies & Packages

- **Gradle Kotlin DSL** (`build.gradle.kts`, `settings.gradle.kts`), **Java `<jvm-version>`** (`JavaLanguageVersion.of(<jvm-version>)`, declared in `project.md`), flags: UTF-8, `-Xlint:all`, `-Werror` (scope away from generated OpenAPI code if it emits warnings), `-parameters`.
- **Approved Stack** (never add/change without explicit approval):
  - Plugins: `org.openapi.generator` (`outputDir = build/generated/openapi`), `org.springframework.boot` (`bootRun`/`bootJar`).
  - Prod (`adapters` only; `domain`/`ports`/`application` pure JDK `<jvm-version>`): `spring-boot-dependencies` BOM, `spring-boot-starter-web`, `spring-boot-starter-validation`, + project outbound libs.
  - Test: JUnit 5, AssertJ, ArchUnit, Testcontainers (`testcontainers-junit-jupiter` + project modules), Awaitility, REST Assured, `spring-boot-starter-test` (`@SpringBootTest` only; exclude transitive Mockito; never Mockito). Optional after asking: extra Testcontainers modules (e.g., Kafka), WireMock.
- **Packages**: `src/main/java/<base-package-path>/` with `.domain.model`, `.domain.services`, `.application`, `.ports.in`, `.ports.out`, `.adapters.in` (e.g., `.rest`), `.adapters.out`.

## Java Modeling, Safety & Idioms

- **Types**: Wrap IDs/concepts in Value Object `record`s (`TaskId`, `TaskTitle`); no raw `String`/`UUID`/`Long` across domain/ports. Entity `equals`/`hashCode` on typed Identity `record`; no public setters. Use `record`s for VOs, Commands, Queries, Domain Events (with `Instant`); `private final` fields; `List.copyOf`/`Set.copyOf`/`Map.copyOf`.
- **Determinism & Purity**: Never call `Instant.now()`, `LocalDate.now()`, `ZonedDateTime.now()`, or `UUID.randomUUID()` in `domain` core (pass `Clock`/timestamps/IDs). No Lombok, reflection, or framework annotations in `domain`, `ports`, or `application`.
- **Nulls & Errors**: Never return `null` from public methods/constructors. Validate eagerly with `Objects.requireNonNull(arg, "arg must not be null")`. `Optional<T>` only as return type for optional lookups (never fields, required record components, or params); never `Optional.get()`. Use `sealed` results or unchecked domain exceptions; never swallow exceptions or broad `catch (Exception)` in `domain`/`ports`.
- **Modern Java**: Exhaustive `switch` without `default` over `sealed`/`enum`; record/guarded patterns; `getFirst()`/`getLast()`; `.toList()`; `java.time` only (no `Date`/`Calendar`); no wildcard imports (static test assertions excepted if noisy); restrained `var`; JavaDoc only on public ports and non-obvious invariants.
- **Concurrency (Adapters Only)**: Prefer Virtual Threads (`Executors.newVirtualThreadPerTaskExecutor()`) and `ReentrantLock` over unmanaged pools or `synchronized` around blocking I/O (including async event bus).

## OpenAPI Codegen & Spring Boot

- Generate Spring stubs (`interfaceOnly = true`) from `<openapi-spec>` with `outputDir = build/generated/openapi` (producing `src/main/java` under `<base-package>.api` and `<base-package>.api.model`). Controllers live in `src/main/java/<base-package-path>/adapters/in/rest/`.
- **Composition Root**: `@SpringBootApplication` at `<base-package>` (outside the 4 layers). Wire `application` and `adapters.out` explicitly via `@Bean`; never use `@Service`/`@Component`/`@Repository` in `domain`/`ports`/`application`/`adapters.out`. For `adapters.in.rest`, use either `@RestController` (injecting `@Bean` `ports.in`) or `@Bean`—never both.
- **Isolation & Runtime**: `<base-package>.api..` and `org.springframework..` allowed only in `adapters.in.rest` and composition root. Config in `src/main/resources/application.properties` (overridable via env vars/CLI). Run `./gradlew bootRun`, package `./gradlew bootJar`.

## Testing Stack & ArchUnit

- `ports/in/<InboundPortName>Test.java` (`InboundPortTestSupport.java` with shared Testcontainers/wiring + per-test DB isolation), `adapters/in/rest/<ControllerName>Test.java` (REST Assured + `@SpringBootTest(webEnvironment = RANDOM_PORT)`), `architecture/`, and optional `domain/.../*Test.java` *only* for approved complex pure domain logic (pure JDK, zero mocks/adapters/Spring).
- Map EARS 1-to-1 with JUnit 5 (`@Nested`, `@DisplayName`), AssertJ, Awaitility (never `Thread.sleep(...)`); zero Mockito/fakes.
- **ArchUnit**: Enforce hexagonal dependencies (including `adapters.out` free of `<base-package>.api..` and `org.springframework..`) and `src/test` rules (behavioral tests in `ports.in..`/`adapters.in.rest..`, plus `domain..` only for approved complex pure domain logic free of adapters/Spring/mocks; architecture tests in `architecture..`; matching `<InboundPortName>Test` & `<ControllerName>Test`; no direct domain behavior calls from `ports.in..`; never `allowEmptyShould(true)`).

## JVM Containerization

- Multi-stage `Dockerfile`: pinned `<build-image>` JDK build (`./gradlew bootJar --no-daemon`) + minimal pinned `<runtime-image>` JRE runtime (matching `<jvm-version>` in `project.md`).
- Copy `gradlew`, `gradle/`, `build.gradle.kts`, `settings.gradle.kts` before `src/`; exclude `build/` and `.gradle/` in `.dockerignore`.
- `ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75.0", "-jar", "/app/app.jar"]`. Local run: `./gradlew bootRun` against `docker compose up <db-service>`.
