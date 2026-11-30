---
name: openapi-rest
description: >-
  Guide for contract-first OpenAPI 3.x specifications, REST payloads, server stub generation,
  `adapters.in.rest` controllers, and HTTP `curl` examples. Use this skill whenever designing,
  editing, reviewing, or implementing HTTP REST APIs, `<openapi-spec>`, REST controllers, or
  `<http-examples-doc>`.
---

# OpenAPI & REST Adapter Runbook

Language-agnostic rules for contract-first HTTP REST APIs. Combine this skill with the `<openapi-spec>` and `<http-examples-doc>` paths in `project.md` and any active stack-specific rules.

## Contract-First Specification

- Specify all HTTP REST APIs in `<openapi-spec>` (OpenAPI 3.x) and obtain explicit user approval before writing `tasks.md`, generating stubs, or implementing controllers.
- Reuse the standard pagination parameters and command/error schemas in [common-schemas.yaml](./resources/common-schemas.yaml).

## Payload Conventions

- **Naming**: Request schemas end with `RequestPayload` (e.g., `CreateTaskRequestPayload`); response schemas end with `ResponsePayload` (e.g., `TaskResponsePayload`, `ErrorResponsePayload`).
- **Collections & Pagination**:
  - Wrap collections in a plural `*ResponsePayload` (e.g., `TasksResponsePayload`) containing the items array, the query parameters used, and `count` (number of items returned in the current page)—never return raw JSON arrays.
  - Every collection, list, or search endpoint accepts `pageNumber` (0-based integer, default `0`) and `pageSize` (integer `1`–`100`, default `20`) and returns results in a deterministic sort order.
- **Errors**: All `4xx`/`5xx` error responses use `ErrorResponsePayload` containing `errors`: an array of `{ errorCode, timestamp (date-time), errorDescription }`.

## Command Endpoints

- Every mutating endpoint (`POST`, `PUT`, `PATCH`, `DELETE` — all non-`GET`/non-`OPTIONS` operations) returns:
  - `202 Accepted` with `CommandAcceptedResponsePayload` (`commandId`, `timestamp`), or
  - `4xx`/`5xx` with `ErrorResponsePayload`.

## Generated Stubs & `adapters.in.rest` Controllers

- Generate server stub interfaces and DTOs into the build output directory—never under `./src`.
- Hand-written controllers in `adapters.in.rest` implement the generated interfaces, translate DTOs <-> `domain.model` / `ports.in` (Anti-Corruption Layer), and delegate directly to `ports.in`.
- Keep generated OpenAPI types and web framework types strictly isolated to `adapters.in.rest` and the composition root (never leak them into `domain`, `ports`, `application`, or `adapters.out`).

## HTTP Examples

- Maintain working `curl` examples for every endpoint in `<http-examples-doc>`, updating it with every `<openapi-spec>` change.

## Verification Checklist

Before finishing HTTP API changes, verify:

- [ ] `<openapi-spec>` is updated and approved before code generation and implementation.
- [ ] All request/response schemas follow `*RequestPayload` / `*ResponsePayload` naming; collections are wrapped (no raw arrays) with `pageNumber`, `pageSize`, `count`, and deterministic sorting.
- [ ] All mutating endpoints return `202 Accepted` with `CommandAcceptedResponsePayload`, and all errors return `ErrorResponsePayload`.
- [ ] Server stubs generate outside `./src`; `adapters.in.rest` controllers translate DTOs and delegate to `ports.in` without leaking web/OpenAPI types.
- [ ] `<http-examples-doc>` includes up-to-date `curl` examples for every added or changed endpoint.
