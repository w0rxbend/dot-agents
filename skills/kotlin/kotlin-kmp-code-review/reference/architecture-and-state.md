# Architecture, Models, State, and Dependency Injection

Reference for `kotlin-kmp-code-review`.

## Layering & ViewModel Discipline

- **Business logic out of UI/ViewModels**: Place rules in domain models, use cases/interactors, dedicated mappers, reducers/state transformers, and validators. Repos return app-oriented models (not raw DTOs) and contain no UI logic.
  - *Flag*: composables deciding business rules or transforming raw backend data; ViewModels holding complex decision trees, pricing, validation, filtering, mapping, workflow rules, or delegable orchestration; DTOs leaking into UI/domain.
- **Focused ViewModels**: Keep ViewModels to intent handling, state exposure, and coordination.
  - *Flag*: oversized ViewModels, excessive private helpers, mixed UI state/business rules/mapping/analytics/validation/networking/navigation, or untestable coupling.
- **Separation of concerns & pattern fit**: Preserve boundaries across UI, state holder/VM/presenter, domain, data/repo/API/persistence, mappers/adapters, navigation, and design-system components. Review against *existing* architecture—prefer incremental fixes over speculative rewrites.
  - *Flag*: cross-feature reach-in; UI depending on transport models; bypassed shared abstractions; unjustified platform code in common; copied helpers instead of shared reuse; competing local patterns.

## Model & Boundary Integrity

- Separate data DTOs, domain models, and screen UI models via explicit, discoverable, testable mappers with clear ownership. Require intentional nullability, right-layer optional handling, and tolerance for unknown enum/backend values.
- *Flag*: DTOs or persistence entities leaking into UI/domain; domain models polluted with UI/persistence concerns; screen logic coupled to backend shapes; "god models"; duplicated/unclear mapping ownership.

## State Management Correctness

- Expose explicit, immutable public state with deterministic transitions, single clear ownership, reducers where complexity justifies, and strict separation of durable UI state from transient effects (navigation, toast, snackbar).
- Cover loading/success/empty/error/partial-data/retry states, safe coexistence of submit/refresh/load-more/restore flows, and intentional stale-vs-fresh interactions.
- *Flag*: contradictory flags or impossible state combinations; transient effects modeled as persistent state; replay/duplication-prone events; multi-source mutation without ownership; partial updates yielding invalid state; leaked mutable state.

## DI & Object Lifetime

- Use explicit DI, narrow lifecycle-aligned scoping, testable construction, and injected dispatchers where expected.
- *Flag*: direct instantiation of major collaborators; hidden service locators; overbroad singletons; lifecycle mismatches; stateful caches/coordinators/managers leaking state across features or sessions.

## Navigation & Data Handling

- Centralize navigation consistently; handle partial/missing backend data safely; verify role/permission/session behavior explicitly; handle nullability intentionally (not blanket defensively).
- *Flag*: navigation split unpredictably between UI and state holder; brittle route assumptions; duplicate navigation or repeated snackbars; UI assuming backend completeness.
