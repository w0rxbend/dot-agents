---
name: kotlin-testing-kmp
description: Use when designing, implementing, or reviewing tests in KMP projects — unit tests, instrumented tests, Compose Multiplatform UI tests, test doubles, test strategy, stability, performance, and screenshot testing.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.2.0"
---

# Kotlin Multiplatform Testing

Strict guide for designing, implementing, and reviewing KMP test suites. Optimize for **confidence, speed, signal quality, and maintainability**—never raw coverage percentages alone.

## Defaults & KMP Test-Layer Placement

Prefer a **testing pyramid** (many fast local/unit tests, fewer integration tests, fewest UI/E2E tests), behavior-focused assertions over implementation details, deliberate test doubles, deterministic synchronization, and targeted screenshot tests.

Test-source-set placement must mirror code-source-set placement:

| Source Set | Tooling | Owns | Never Put Here |
|---|---|---|---|
| `commonTest` | `kotlin.test` (`@Test`, `assertEquals`, `assertNotNull`, `assertFailsWith`), `kotlinx-coroutines-test`, `runComposeUiTest` | Shared business rules, domain/use cases, shared repo/mapping logic, shared state holders, shared Compose Multiplatform UI | JUnit4/JUnit5 directly, Robolectric, Android `Context`/`Activity` (breaks native/JS/Wasm) |
| `src/test` / `androidUnitTest` | JUnit + optional Robolectric | Android-only JVM unit tests, Android-only ViewModels, Android framework interactions not needing device fidelity | Pure KMP shared logic (belongs in `commonTest`); device-only assumptions proven solely via Robolectric |
| `src/androidTest` | AndroidX Test | Real Android runtime semantics, platform integration, app-component interactions, selective high-value UI flows | Unit-testable business logic or duplicated coverage |
| iOS / native test sets | Platform/native test tooling | iOS/native-specific behavior | Shared business logic |

## Review Dimensions

1. **Strategy & pyramid** — Lower-level tests should catch most regressions; larger tests validate integration and key user workflows. **Flag**: top-heavy suites dominated by slow UI/E2E tests, business logic only verified end to end.
2. **Behavior over implementation detail** — Verify observable outputs, state transitions, user-visible effects, and business rules—not private structure, unobserved call ordering, or framework internals. **Flag**: tests breaking on harmless refactors, incidental mock call assertions, UI tests asserting widget internals instead of interaction outcomes.
3. **What to test first** — Prioritize business rules, domain/use cases, repository coordination, DTO/domain/UI mapping, state-holder transitions, failure/retry paths, key navigation decisions, and shared UI behavior. **Flag**: heavy testing of trivial pass-throughs while rules, mapping, or error paths go untested.
4. **Local unit tests & `kotlin.test`** — Default to the lowest practical layer: `commonTest` (with `kotlin.test` declared in `commonTest` dependencies) for shared KMP logic across JVM/native/JS/Wasm; `src/test` for Android-only JVM logic; platform test libraries only in platform test source sets. **Flag**: shared logic tested only in `src/androidTest`, emulator/device cost for pure logic, JUnit annotations/assertions in `commonTest`, or `kotlin.test` missing despite shared logic.
5. **Robolectric usage** — Android-only (`src/test` or `androidUnitTest`, never `commonTest`); use intentionally for Android framework behavior on JVM when device fidelity isn't required. **Flag**: Robolectric in shared KMP source sets, Robolectric used for pure business logic, assuming Robolectric proves device-only behavior, or overuse making suites slow/brittle.
6. **Instrumented tests** — Reserve `src/androidTest` for platform integration, app-component interactions, real Android runtime semantics, and selective high-value UI flows. **Flag**: most feature validation living in instrumented tests, local-testable logic run on devices/emulators, blurry/costly layering.
7. **Compose Multiplatform UI tests** — Test genuinely shared UI in common code using `runComposeUiTest` (note: as of mid-2025 requires `@OptIn(ExperimentalTestApi::class)`; verify stability against current release); add platform setup only when required; assert semantics and observable behavior. **Flag**: shared UI validated only via Android tests without reason, skipping common UI tests for heavily shared Compose UI, or locking onto implementation details over semantics.
8. **AndroidX Test setup** — Keep runners, rules, and AndroidX Test dependencies consistent and centralized using standard infrastructure. **Flag**: arbitrary setup drift across modules, duplicated/inconsistent runner/rule config, untrustworthy test infrastructure.
9. **Test doubles & dependency isolation** — Choose deliberately: **fakes** for repositories/data sources and realistic behavior; **stubs** for simple fixed responses; **mocks** only when interaction verification is the point; **spies** sparingly. Isolate network, DB, filesystem, and platform dependencies. **Flag**: mocking everything by default, deep mock trees where a fake is clearer, interaction-heavy/behavior-light tests, real external service dependencies, or fakes diverging so far from production that tests mislead.
10. **Big-test stability** — Control async work deterministically, ensure repeatable environment setup, isolate state between runs, and eliminate flakiness instead of masking nondeterminism with retries. **Flag**: intermittent passes, sleeps/timing assumptions replacing synchronization, global shared state leaking across tests.
11. **Instrumented test performance** — Keep instrumented suites focused on high-value scenarios with lean setup/teardown and no cross-layer duplication; monitor and trim slow suites. **Flag**: large tests where local tests suffice, startup/setup dominating every test, suites too slow to run regularly.
12. **UI behavior tests** — Model realistic user actions and assert visible behavior/meaningful semantics on user flows. **Flag**: brittle tree-shape assertions or low-value rendering checks crowding out user flows.
13. **Screenshot testing** — Complement (never replace) behavioral tests on stable visual surfaces: design-system components, stable destination screens, major adaptive variants, key theme/locale states, with controlled baselines. **Flag**: screenshots as primary behavioral signal, churning baselines on unstable surfaces, noisy low-value screenshot sprawl.
14. **Shared-vs-platform placement** — Mirror code source sets cleanly (`commonTest` vs `src/test` vs `src/androidTest` vs iOS/native); keep `kotlin.test` consistent in common code and platform setup out of shared tests. **Flag**: shared logic tested only on Android, JUnit in `commonTest`, Android context/activity leaking into shared tests, unclear layer ownership.
15. **State-holder, flow, repository & mapping testing** — Test state holders deterministically outside UI covering loading, success, empty, error, retry, partial-data, and separate one-time events; directly unit-test DTO/domain/UI mappers and repository coordination, SSOT, conflict resolution, and error handling. **Flag**: state/event behavior inferred only through UI rendering, timing-based flow tests, mapping/conflict bugs only caught via broad integration or manual QA.

## Severity & Anti-Patterns

- **High** (undermines suite trust): business logic covered only by UI/instrumented tests; highly flaky big tests or timing/sleep-driven UI tests; no clear local vs instrumented separation; shared KMP logic untested or tested only through one platform; Android-specific assumptions or JUnit inside `commonTest`.
- **Medium** (maintenance/runtime cost): mock overuse where fakes fit; Robolectric used too broadly; noisy/poorly targeted screenshot tests or screenshots replacing behavior tests; oversized/low-signal instrumented suite or duplicated large tests across layers; missing direct tests for key state transitions.
- **Low** (worth improving): unclear test naming; isolated mocks replaceable by fakes; preview/screenshot variants needing tighter targeting.

## Required Output Format

Be direct and practical. Never praise a suite just for having many tests; state clearly why weak strategy fails.

1. **Testing summary**: overall strategy, pyramid shape, local / Robolectric / instrumented / UI / screenshot split, shared-vs-platform placement.
2. **What is structurally sound**: concrete strengths only.
3. **Issues by review dimension**: strategy and pyramid; what is being tested; local tests; Robolectric usage; instrumented tests; Compose Multiplatform UI tests; AndroidX Test setup; test doubles; stability; performance; UI behavior tests; screenshot tests; shared-vs-platform placement; state-holder/flow tests; repository/mapping tests.
4. **Severity for each issue**: `high` / `medium` / `low`.
5. **Concrete recommendations**: tests to move down the pyramid, mocks to replace with fakes/stubs, local vs instrumented splits, shared UI to cover in common tests, high-value screenshot targets, flakiness/runtime fixes.
6. **Suggested target structure**: proposed test-layer split if useful.
7. **Open risks**: migration cost, flakiness left to investigate, platform-specific validation still required.

## References

- Android testing fundamentals: https://developer.android.com/training/testing/fundamentals
- What to test: https://developer.android.com/training/testing/fundamentals/what-to-test
- Test doubles: https://developer.android.com/training/testing/fundamentals/test-doubles
- Testing strategies: https://developer.android.com/training/testing/fundamentals/strategies
- Local unit tests: https://developer.android.com/training/testing/local-tests
- Robolectric: https://developer.android.com/training/testing/local-tests/robolectric
- Instrumented tests: https://developer.android.com/training/testing/instrumented-tests
- Big test stability: https://developer.android.com/training/testing/instrumented-tests/stability
- Instrumented test performance: https://developer.android.com/training/testing/instrumented-tests/performance
- AndroidX Test setup: https://developer.android.com/training/testing/instrumented-tests/androidx-test-libraries/test-setup
- UI tests: https://developer.android.com/training/testing/ui-tests
- Behavior UI tests: https://developer.android.com/training/testing/ui-tests/behavior
- Screenshot testing: https://developer.android.com/training/testing/ui-tests/screenshot
- Compose Multiplatform UI testing: https://kotlinlang.org/docs/multiplatform/compose-test.html
- kotlin.test API: https://kotlinlang.org/api/latest/kotlin.test/
