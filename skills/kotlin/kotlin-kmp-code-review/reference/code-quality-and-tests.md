# Reusability, Internal APIs, Static Analysis, Tests, Observability, and Docs

Reference for `kotlin-kmp-code-review`.

## Reusability & File Organization

- **Extraction**: Extract only when duplication is real, naming is clear, and maintainability improves. *Flag*: duplicated UI blocks, repeated transforms/validation, duplicated sealed-state handling, divergent copies of business rules across features, misplaced ad hoc extensions.
- **Files & complexity**: Give standalone units (classes, interfaces, mappers, validators, reducers, reusable components) their own files; don't split tiny private helpers unnecessarily. *Flag*: multi-purpose files mixing unrelated classes or UI + mapping + orchestration; discoverability-hurting nesting; buried helpers; long files/methods; high cyclomatic complexity; deep nesting; "private helper graveyards".

## Internal API Design

- Keep APIs narrow, cohesive, immutable-by-default, named for business intent, and hard to misuse.
- *Flag*: broad/ambiguous signatures; boolean parameter smells; multi-responsibility methods; mutable public surfaces; leaked internals; callers forced to know internal detail; misplaced extensions; mixed command/query APIs; unclear callback ordering/contracts; poor naming/ownership.

## Static Analysis & Code Quality

Review as if code must pass `ktlint`, `detekt`, Android/Kotlin lint, and Compose static analysis even before running tools:
- *Flag*: long files/methods; high cyclomatic complexity; deep nesting; magic numbers; poor/inconsistent naming; nullable or scope-function misuse; hidden side effects; dead code; unused params/imports/helpers; weak visibility modifiers; misplaced extensions.

## Testing Expectations

Review testability/gaps even when tests weren't requested; skip trivial wiring, require tests for meaningful logic:
- **Expect coverage**: domain logic, mappers, validators, reducers/transforms, VM state transitions, nontrivial repo orchestration, concurrency/races, boundary serialization/parsing, UI state snapshots (if used).
- *Flag*: untestable logic in composables; tight platform coupling or missing seams; high-risk logic without tests; missing failure, retry, empty, partial-data, duplicate-action, or race tests.

## Observability & Diagnosability

- Require structured, privacy-safe logs and clear error propagation correlating submit/retry/failure flows back to a feature path, distinguishing degraded states from real faults.
- *Flag*: silent/swallowed failures lacking logs/analytics/surfaced state; unstructured/noisy logs; missing high-risk context; sensitive data in logs/analytics; uncorrelatable diagnostics.

## Documentation & Discoverability

- Add concise comments for non-obvious decisions, hidden invariants, surprising constraints, architectural choices, and reusable abstraction contracts alongside discoverable naming/layout.
- *Flag*: undocumented decisions/invariants; reusable abstractions with unclear usage; naming obscuring ownership.
