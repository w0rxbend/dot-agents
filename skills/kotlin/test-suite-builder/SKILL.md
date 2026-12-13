---
name: test-suite-builder
description: Design and generate layered Kotlin + Spring JVM backend tests across unit, slice, and integration levels. Use for business logic, controllers, repositories, security, serialization, or workflows with JUnit 5, MockK, coroutines (`runTest`), and Testcontainers without overusing `@SpringBootTest`; for KMP/Compose tests use `kotlin-testing-kmp`.
metadata:
  short-description: "Design layered Kotlin/Spring tests"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/test-suite-builder
---

# Test Suite Builder

## Layered Test Strategy
Pick the lightest deterministic test that fails before the fix. Classify what must be proven first (business logic, HTTP contract/validation, repository queries, serialization, security, cross-component or DB/broker integration):
- **Unit**: pure domain logic, calculations, decision tables, deterministic branching. Never pull in Spring context for domain branching.
- **Slice**: framework boundaries — `@WebMvcTest` (`MockMvc`) for MVC or `WebTestClient` for WebFlux, `@DataJpaTest` for repositories, focused JSON/security slices. Test wiring, serialization, or validation bugs at slice/wire level above unit tests.
- **Integration**: `@SpringBootTest` + Testcontainers only when a realistic app graph or real DB/broker boundary must be proven. Never add slow infra tests silently to fast unit suites.

## Kotlin & Suite Rules
- Prefer JUnit 5, MockK (unless repo standardizes otherwise), readable backtick names matching repo style, `runTest`/coroutine test toolkit, and reusable fixtures/builders/object mothers that cut noise without hiding behavior.
- Cover: success path, validation failures, business-rule failures, edge cases (nullability, optional fields, empty collections, duplicates), and ≥1 regression test for the motivating bug/change.
- Keep setup explicit and local with one clear failure reason per test. Inject deterministic clocks/IDs—no uncontrolled time, randomness, or shared mutable state.
- Avoid mock-interaction-only tests proving nothing observable or coupling assertions to private internals.

## Persistence, Security & Async Gotchas
- **Transactions & DB**: rollback-only `@Transactional` tests hide commit-time failures (unique constraints, triggers, transaction listeners)—use explicit flush or real commit boundaries. Prefer Testcontainers matching the real DB/broker over H2 when dialect, JSON, locking, indexes, or transaction semantics matter; reused containers require strict state isolation.
- **Concurrency**: single-threaded rollback tests cannot prove deadlocks/races; use multiple transactions and explicit synchronization.
- **Mocks**: avoid overusing `@MockBean` (turns integration tests into slow unit tests with hidden wiring).
- **Security**: prove both `401` and `403`, not just the authorized happy path.
- **Async/events**: use controlled schedulers, latches, or Awaitility—no `Thread.sleep`.

## Output Contract
- `Test plan`: layers and rationale.
- `Generated tests`: concrete test classes or patch plan.
- `Test data support`: builders, fixtures, or factories.
- `Coverage gaps`: uncovered high-risk cases.
- `Verification`: commands and tests failing before the fix.
