# OpenAPI & REST Adapter Rules

- **Contract-First**: Specify HTTP REST APIs in `<openapi-spec>` (OpenAPI 3.x).
- **Payloads**:
  - Requests end with `RequestPayload` (`CreateTaskRequestPayload`); responses end with `ResponsePayload` (`TaskResponsePayload`, `ErrorResponsePayload`).
  - Wrap collections in plural `*ResponsePayload` (`TasksResponsePayload`) containing items, query params used, and `count` (number of items returned in the current page; never raw arrays). Every collection/list/search endpoint accepts `pageNumber` (0-based, default `0`) and `pageSize` (`1`–`100`, default `20`) and returns results in a deterministic sort order.
  - All errors use `ErrorResponsePayload` with `errors`: `[{ errorCode, timestamp (date-time), errorDescription }]`.
- **Commands**: All `POST`, `PUT`, `PATCH`, `DELETE` (non-`GET`/non-`OPTIONS`) endpoints return `202 Accepted` with `CommandAcceptedResponsePayload` (`commandId`, `timestamp`) or `4xx`/`5xx` with `ErrorResponsePayload`.
- **Stubs & Controllers**: Generate server stub interfaces/DTOs into build output (never `./src`). Hand-written `adapters.in.rest` controllers implement generated interfaces, translate DTOs <-> `domain.model`/`ports.in` (ACL), and delegate to `ports.in`. Restrict generated OpenAPI and web framework types to `adapters.in.rest` and composition root.
- **Examples**: Maintain all endpoint `curl` examples in `<http-examples-doc>`, updating it with every `<openapi-spec>` change.
