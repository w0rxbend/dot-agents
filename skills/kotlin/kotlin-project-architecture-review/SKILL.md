---
name: kotlin-project-architecture-review
description: Use when reviewing KMP architecture, feature proposals, PR structure, layer boundaries, state-holder design, Android entry-point discipline, source-set placement, modularization, and long-term maintainability in Kotlin Multiplatform / Compose Multiplatform projects.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "4.1.0"
---

# Kotlin Multiplatform Architecture Review

Strict **architecture-only** review for KMP feature proposals, structural PRs, migrations, and refactors (source-set/module placement, state-holder strategy, navigation, deep-link/intent/manifest surfaces, SSOT/persistence/repository/domain boundaries, Android entry-point delegation, cross-feature coordination, security/privacy, and rollout safety).

For implementation-level review (Compose recomposition, coroutine misuse, static analysis, line-level style/refactors), use `kotlin-kmp-code-review`.

## Defaults & Priorities

Optimize for **maintainability, correctness, consistency, architectural clarity, safe evolution, and production resilience**—not theoretical purity. Unless a codebase has a strong deliberate reason otherwise, enforce:

- **SSOT & UDF**: One writable source of truth per key data type; unidirectional data flow; UI driven from data models.
- **State & async**: State holders (ViewModel, presenter, reducer, state machine) expose immutable UI state and accept user actions; Coroutines/Flow handle async work and observable state.
- **Layers**: Separate UI, optional domain (only for complex/reused business logic), data (repositories coordinating app data while hiding transport, persistence, and SDKs), and platform integration at edges.
- **Entry points & resilience**: Android components are lifecycle-bound entry points, not business-logic containers; handle partial data, unknown values, and rollout skew defensively; build observability into high-risk flows; enforce minimal explicit trust boundaries for auth, session, admin, and privileged flows.

## Review Dimensions

The 22 dimensions live in `reference/`. Load **only** the files matching the proposal—never load all by default, and never judge a relevant dimension without reading its reference file first.

| File | Covers |
|---|---|
| [`reference/dimensions-core.md`](reference/dimensions-core.md) | 1–10: SSOT; UDF; Android entry-point discipline; UI layer; State-holder quality; Domain layer; Data layer; Failure model; Layering; Dependency boundaries & lifetime |
| [`reference/dimensions-kmp-modularity.md`](reference/dimensions-kmp-modularity.md) | 11–15: KMP source sets; Shared vs platform boundaries; Module boundaries; Navigation & Android component interaction; Manifest & exported surface |
| [`reference/dimensions-resilience.md`](reference/dimensions-resilience.md) | 16–22: Security & privacy; Configuration resilience; Resources & presentation boundaries; Observability; Compatibility, migration & rollout safety; Testability; Consistency with existing patterns |

## Review Method

1. **Scope the change**: What changes, problem solved, affected layers/modules/entry points/source sets, local vs cross-cutting impact, new ownership.
2. **Check structural fit**: Evaluate relevant dimensions from `reference/` (ownership, layering, SSOT, state holders, repo/domain, shared/platform split, Android delegation, navigation/entry points, trust boundaries, rollout/migration).
3. **Check evolution cost**: Future feature friction, parallel patterns, target/module/feature coupling, production diagnosability, testability without fragile E2E dependence.
4. **Prefer targeted fixes**: Avoid broad rewrites unless fundamentally broken—narrow responsibility, restore ownership, move to the right boundary, shrink exported surface, simplify shared/platform splits, clarify module roles, make rollout/failure handling explicit.
5. **Deliver verdict**: Separate structurally sound, structurally risky, locally fixable, and needing broader migration planning.

## Severity & Anti-Patterns

- **High**: No SSOT; bidirectional/ad hoc state mutation; business logic in composables/Activities/Fragments; repositories bypassed by upper layers; platform APIs in `commonMain`; major module-boundary violations; manifest/intent-filter bypasses or overexposed privileged entry points; UI-only authorization/permission checks; untrusted external input bypassing boundaries; rollout assuming synchronized upgrades.
- **Medium**: Pass-through or weakly justified domain layer; state-holder-free complex screens or oversized state holders; DTO/transport leakage into presentation; unclear module ownership; hidden/inconsistent failure model; observability gaps or critical flows lacking diagnosable ownership; weak migration/partial-data resilience; large shared abstractions hiding platform behavior or convenience-driven source-set placement; portability cost without reuse benefit; competing parallel patterns; E2E/large-integration-only testability.
- **Low**: Obscure ownership naming; clearer package split or route modeling needed; tests missing key transitions; diagnostics could be more deliberate; correct ownership not obvious from design.

## Required Output Format

Be direct, practical, and precise—no vague praise or polite filler. Review like an architect maintaining the system for years.

1. **Verdict**: `good fit` | `acceptable with revisions` | `poor fit`
2. **Architecture summary**: what changes; affected layers, modules, source sets, Android entry points; local adjustment vs broader shift.
3. **What is structurally sound**: concrete strengths only.
4. **Issues by review dimension**: applicable dimensions (SSOT; UDF; Android component boundaries; UI; state-holder quality; domain; data; failure model; dependency/lifetime; source sets; shared vs platform; modularization; navigation/intents/manifest; security/privacy; responsiveness/resources; observability; compatibility/rollout; testability; pattern consistency; other).
5. **Severity for each issue**: `high` / `medium` / `low`.
6. **Concrete recommendations**: exact layer/module/source-set moves, delegation/ownership fixes, rollout/migration/auth hardening, scope narrowing.
7. **Suggested target structure**: proposed module/package/source-set/entry-point layout and ownership map if useful.
8. **Open risks**: migration cost, rollout, backward compatibility, operational/debugging, cross-platform consistency.

## References

- Android app architecture: https://developer.android.com/topic/architecture
- Android architecture recommendations: https://developer.android.com/topic/architecture/recommendations
- Android UI layer: https://developer.android.com/topic/architecture/ui-layer
- Android domain layer: https://developer.android.com/topic/architecture/domain-layer
- Android data layer: https://developer.android.com/topic/architecture/data-layer
- Android app fundamentals: https://developer.android.com/guide/components/fundamentals
- KMP project structure: https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html
- KMP hierarchy: https://kotlinlang.org/docs/multiplatform/multiplatform-hierarchy.html
