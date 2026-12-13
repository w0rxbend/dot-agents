---
name: error-model-validation-architect
description: Design and implement consistent API validation and error-handling contracts for Kotlin + Spring backends. Use for error payloads, RFC 7807 Problem Details, mapping framework/domain/security exceptions, HTTP status codes, `@ControllerAdvice`, or preventing internal-detail leakage.
metadata:
  short-description: "Design safe and consistent API errors"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/error-model-validation-architect
---

# Error Model & Validation Architect

## Read First
- Endpoint contracts, sample payloads, existing exceptions/error envelopes, validation annotations, custom validators, business-rule failures.
- `@ControllerAdvice`, security handlers, framework defaults, logging/PII and correlation-ID conventions.

## Error Taxonomy & Status Mapping
Separate failure categories—never collapse them into one generic envelope or default framework error shape:
- `400`: malformed request, unreadable JSON, type mismatch, transport validation failure (never map all domain failures to `400`).
- `401` / `403`: authentication (`401`) vs. authorization (`403`).
- `404`: resource absent.
- `409`: state conflicts, optimistic locking, duplicate idempotency keys, uniqueness races.
- `422`: structurally valid payload violating business rules.
- `429` / `502` / `503` / `504`: deliberate gateway or downstream dependency contract outcomes.
- `500`: genuinely unexpected internal failures only. Map downstream errors deliberately—do not blindly propagate remote `500`s; decide whether to expose or domain-normalize them.

## Contract & Payload Rules
- Separate stable, versionable machine-readable codes (surviving internal exception refactors) from human messages; clients must not parse prose.
- Consistently choose aggregated vs. first-failure field errors, preserve nested field paths for objects/collections, and return the most user-actionable signal without stacking redundant errors across layers.
- Explicitly define handling for unknown fields, enum mismatches, unreadable dates, and localization ownership (server, client, docs).
- Include correlation/trace IDs only if consistently produced platform-wide.
- With RFC 7807 Problem Details, separate stable vs. internal extensions and verify framework-generated payloads do not diverge from custom ones on upgrades.

## Kotlin + Spring Validation & Framework Coverage
- Separate transport validation from domain validation; validate non-request-scoped config/invariants at startup.
- Use Kotlin `@field:` targets on Bean Validation annotations for DTO constructor properties; prefer dedicated validators/domain rules over regex abuse.
- Handle `MethodArgumentNotValidException`, `ConstraintViolationException`, `HttpMessageNotReadableException`, `MethodArgumentTypeMismatchException`, missing-parameter, and unsupported media-type exceptions explicitly.
- Align `AuthenticationEntryPoint` and `AccessDeniedHandler` with `@ControllerAdvice` so security errors follow the shared contract.
- Keep async, scheduled, and messaging failure reporting separate from HTTP envelopes.

## Security & Logging
- Never leak stack traces, SQL fragments, class names, tokens, or secrets to clients.
- Client payloads aid recovery; server logs aid operator diagnosis (separate detail levels, respect PII policy).

## Output Contract
- `Error taxonomy`: categories and stable codes.
- `Status mapping`: failure/exception → HTTP status and rationale.
- `Payload shape`: required fields per error.
- `Framework coverage`: explicitly handled framework/security exceptions.
- `Minimal implementation plan`: advice class, exception types, tests.
- `Logging rule`: server logs vs. client-exposed fields.
