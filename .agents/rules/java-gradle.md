# Java 27 & Gradle Rules

All reusable Java, Gradle, Spring Boot, OpenAPI Generator, JVM, and Java test-stack conventions live here. Project-specific coordinates (`<base-package>`, `<base-package-path>`, entry point class, database drivers, and Compose services) are defined in `.agents/rules/project.md`.

## Build & Toolchain

- **Gradle Kotlin DSL**: Use `build.gradle.kts` and `settings.gradle.kts`.
- **Java Version**: Target Java 27 via the Gradle Java toolchain (`JavaLanguageVersion.of(27)`).
- **Strict Compiler Flags**: Compile all Java sources with UTF-8 encoding, `-Xlint:all`, `-Werror` (warnings fail the build), and `-parameters`.
- **Approved Stack Dependencies** (see `.agents/rules/project.md` for project-specific DB/client dependencies; do not add or change without explicit approval per `.agents/rules/workflow.md`):
  - Plugins: **`org.openapi.generator`** (generates Spring REST server stubs into `build/generated/openapi`), **`org.springframework.boot`** (`bootRun` / `bootJar`).
  - Production (`adapters` only; `domain` and `ports` stay pure JDK 27): **`org.springframework.boot:spring-boot-dependencies`** (BOM), **`spring-boot-starter-web`**, **`spring-boot-starter-validation`**, plus project-specific outbound adapter libraries in `.agents/rules/project.md`.
  - Test only (currently configured): **JUnit 5 (Jupiter)**, **AssertJ**, **ArchUnit**, **Testcontainers (`testcontainers-junit-jupiter` + project-specific modules in `.agents/rules/project.md`)**, **Awaitility**, **REST Assured**, **`spring-boot-starter-test`** (for `@SpringBootTest` HTTP integration tests only; never use Mockito per `.agents/rules/testing.md`).
  - Test only (approved tools to add when a feature requires external systems, after asking): additional **Testcontainers** modules (e.g., Kafka) and **WireMock** (for external HTTP APIs).

## Project & Package Structure

Single Gradle project under `<base-package>` (from `.agents/rules/project.md`). All production code lives under `src/main/java/<base-package-path>/` in 4 top-level packages (see `.agents/rules/architecture.md` for the generic directory structure, layer responsibilities, and dependency rules):

- `<base-package>.domain`
  - `<base-package>.domain.model` (depends only on `domain.model` and the JDK)
  - `<base-package>.domain.services` (depends only on `domain.model`, `domain.services`, and the JDK)
- `<base-package>.application` (depends only on `domain` core, `ports`, and the JDK)
- `<base-package>.ports`
  - `<base-package>.ports.in` (depends only on `domain.model` and the JDK)
  - `<base-package>.ports.out` (depends only on `domain.model` and the JDK)
- `<base-package>.adapters`
  - `<base-package>.adapters.in` (e.g., `<base-package>.adapters.in.rest`, which may also use generated `<base-package>.api..` and Spring Web types)
  - `<base-package>.adapters.out` (concrete persistence, async event bus, and external client implementations)

## Domain & Type Modeling

- **No Primitive Obsession**: Wrap domain identifiers and meaningful domain concepts in dedicated Value Object `record`s (e.g., `TaskId`, `TaskTitle`) rather than passing raw `String`, `UUID`, or `Long` across domain and port boundaries.
- **Entities**: Implement `equals` and `hashCode` based on typed Identity (`record` Value Object), not mutable attributes.
- **Intention-Revealing Domain Methods**: Never expose public setters (`setX(...)`) on domain entities; model state changes as expressive domain methods (e.g., `complete(...)`, `cancel(...)`).
- **Immutability by Default**:
  - Use Java `record`s for Value Objects, Commands, Queries, and Domain Events (with an explicit occurrence `Instant`).
  - Make fields `private final` wherever possible and defensively copy collections with `List.copyOf`, `Set.copyOf`, or `Map.copyOf`.
- **Deterministic Time & IDs in `domain` Core**:
  - Never call `Instant.now()`, `LocalDate.now()`, `ZonedDateTime.now()`, or `UUID.randomUUID()` directly inside `domain` core logic.
  - Pass `Clock`, timestamps, or generated IDs into domain methods/factories so behavior remains deterministic.
- **Zero Framework Magic**: No Lombok, no reflection, and no framework annotations in `domain` or `ports`.

## Null Safety & Error Modeling

- **Never Return `null`**: Public methods and constructors must never return `null`.
- **Eager Validation**: Validate invariants and non-null inputs immediately in constructors / compact constructors using `Objects.requireNonNull(arg, "arg must not be null")` and explicit domain checks.
- **Strict `Optional<T>` Usage**:
  - Use `Optional<T>` only as return types for genuinely optional lookups — never as fields, required record components, or method parameters.
  - Never call `Optional.get()`; use `orElseThrow(...)`, `map(...)`, `flatMap(...)`, or `ifPresentOrElse(...)`.
- **Explicit Error Modeling**:
  - Model expected domain outcomes with `sealed` result hierarchies or expressive unchecked domain exceptions.
  - Never swallow exceptions or use broad `catch (Exception)` blocks in `domain` or `ports`.

## Modern Java 27 Idioms & Code Hygiene

- **Exhaustive Pattern Matching**: Use `sealed` interfaces/classes and `switch` expressions **without a `default` branch** over `sealed` types and `enum`s so the compiler catches unhandled variants.
- Use record patterns, guarded patterns, sequenced collections (`getFirst()`, `getLast()`), and `.toList()` (unmodifiable) over `.collect(Collectors.toList())`.
- Use `java.time` (`Instant`, `Duration`, `LocalDate`, `ZoneId`, `Clock`) exclusively — never legacy `java.util.Date` or `Calendar`.
- **No Wildcard Imports**: Avoid `import foo.*;` (static assertions in tests excepted only if explicit imports become noisy; prefer explicit imports everywhere).
- **Restrained `var`**: Use `var` only when the concrete type is immediately obvious on the right-hand side.
- **Concise Documentation**: Prefer clear, small, self-documenting code; write JavaDoc only for public port contracts and non-obvious domain invariants.

## Concurrency (Adapters Only)

- When concurrency is needed in adapters (including the in-process async event bus in `adapters.out`), prefer Virtual Threads (`Executors.newVirtualThreadPerTaskExecutor()`) and `ReentrantLock` over unmanaged thread pools or `synchronized` blocks around blocking I/O.

## OpenAPI Codegen & REST Adapter (Java / Spring)

- Generate Spring server stub interfaces (`interfaceOnly = true`) and transport DTOs from `<openapi-spec>` using `org.openapi.generator` into `build/generated/openapi/src/main/java` (never under `./src`).
- Generated packages:
  - `<base-package>.api` (API interfaces)
  - `<base-package>.api.model` (request/response DTOs)
- Hand-written REST controllers live under `src/main/java/<base-package-path>/adapters/in/rest/` and implement the generated API interfaces.
- Generated OpenAPI classes (`<base-package>.api..`) and Spring framework types (`org.springframework..`) are permitted only in `adapters.in.rest` and the composition root.

## Spring Boot & Application Entry Point

- **Composition Root**: Place the runnable Spring Boot entry point (`@SpringBootApplication`, defined in `.agents/rules/project.md`) at `<base-package>` (outside `domain`, `ports`, `application`, and `adapters`).
- **Explicit Bean Wiring**: Wire concrete `application` and `adapters.out` beans explicitly via `@Bean` methods in the composition root—never place `@Service`, `@Component`, or `@Repository` annotations in `domain`, `ports`, `application`, or `adapters.out`. For `adapters.in.rest` controllers, either annotate with `@RestController` (injecting `@Bean`-wired `ports.in` ports via constructor) or register via `@Bean` without duplicate component scanning—never both.
- **Externalized Configuration**: Configure runtime settings (e.g., `server.port`, database URI and database name) in `src/main/resources/application.properties` (overridable via environment variables or command-line properties).
- **Runnable via Gradle**: Use the `org.springframework.boot` Gradle plugin so the application can be started locally with `./gradlew bootRun` and packaged with `./gradlew bootJar`.
- **Strict Spring Isolation**: Spring Boot types and annotations are permitted only in the composition root (`<base-package>` entry point/config) and `adapters.in.rest` (see `.agents/rules/architecture.md` for layer dependency rules).

## Testing Stack & ArchUnit

Implements the language-agnostic testing rules in `.agents/rules/testing.md` using the Java test stack:

- **Test Package Layout & Naming**:
  - **Inbound port tests**: `src/test/java/<base-package-path>/ports/in/<InboundPortName>Test.java` (at least one dedicated test class per `ports.in` interface), sharing Testcontainers lifecycle and real adapter wiring via `InboundPortTestSupport.java` with per-test database isolation.
  - **HTTP API tests**: `src/test/java/<base-package-path>/adapters/in/rest/<ControllerName>Test.java` (one per REST controller) implemented with **REST Assured** and `@SpringBootTest(webEnvironment = RANDOM_PORT)` from `spring-boot-starter-test`.
  - **Architecture tests**: `src/test/java/<base-package-path>/architecture/`.
- **JUnit 5, AssertJ & Awaitility**:
  - Map EARS criteria 1-to-1 to **JUnit 5** tests using `@Nested` and `@DisplayName`, with **AssertJ** assertions.
  - For asynchronous command handling, use **Awaitility** to wait for eventual state changes — never use `Thread.sleep(...)`.
- **Zero Code Mocking**:
  - Never mock Java classes or interfaces (no **Mockito** or other mocking frameworks, and no hand-written fakes bypassing real adapters).
  - Use **Testcontainers** for standard infrastructure and **WireMock** for external HTTP APIs (only add additional Testcontainers modules or WireMock dependencies to Gradle when needed, with explicit user approval per `.agents/rules/workflow.md`).
- **ArchUnit Verification**:
  - Maintain an **ArchUnit** test suite enforcing all hexagonal dependency rules from `.agents/rules/architecture.md` (including verifying `adapters.out` has no dependency on `<base-package>.api..` or `org.springframework..`).
  - Include ArchUnit checks over `src/test` verifying behavioral tests reside under `<base-package>.ports.in..` or `<base-package>.adapters.in.rest..` (architecture tests under `<base-package>.architecture..`), every `ports.in` interface has a matching `<InboundPortName>Test`, every HTTP REST controller has a matching `<ControllerName>Test`, and tests do not call domain behavior/evaluation methods directly (never mask empty test scans with `allowEmptyShould(true)`).

## Docker & JVM Containerization

Implements the language-agnostic container rules in `.agents/rules/docker.md` for Java 27 / Gradle:

- **Multi-stage `Dockerfile`**:
  - Build stage uses a pinned Java 27 JDK image to build the Spring Boot executable JAR (`./gradlew bootJar --no-daemon`).
  - Runtime stage uses a minimal pinned Java 27 JRE image (never ship the JDK, Gradle cache, or source code).
- **Layer caching & `.dockerignore`**:
  - Copy Gradle wrapper and build scripts (`gradlew`, `gradle/`, `build.gradle.kts`, `settings.gradle.kts`) before `src/` so dependency layers stay cached.
  - Exclude `build/` and `.gradle/` in `.dockerignore`.
- **JVM `ENTRYPOINT`**: Use exec form (`ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75.0", "-jar", "/app/app.jar"]`) so `SIGTERM` reaches the JVM directly for graceful shutdown.
- **Local run with Compose DB**: Run `./gradlew bootRun` against `docker compose up <db-service>` (from `.agents/rules/project.md`).
