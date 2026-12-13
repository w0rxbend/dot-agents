---
name: kotlin-kmp-code-review
description: Use when reviewing implemented Kotlin Multiplatform / Compose Multiplatform code for architecture consistency, business-logic placement, state correctness, concurrency, Compose quality, design-system usage, security, performance, resilience, and maintainability.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "4.2.0"
---

# Kotlin Multiplatform Code Review

Review implemented KMP/Compose code (applied changes, refactors, PRs, bug fixes) critically and practically as a senior mobile architect protecting long-term maintainability. Prefer targeted fixes preserving current architecture over unnecessary rewrites.

Standalone for normal implementation reviews; does **not** require `kotlin-project-architecture-review` by default. **Escalate** and explicitly recommend `kotlin-project-architecture-review` if the change materially alters: module boundaries, source-set placement, shared-vs-platform boundaries, feature-level source-of-truth ownership, Android entry-point ownership, navigation architecture, manifest/exported surface, or feature-level layering strategy.

## Reference Checklists (Read on Demand)

Read **only** the files matching the change under review—do not load all by default. Before judging any relevant dimension, read its file; never infer unread rules.

| File | Dimensions Covered |
|---|---|
| [`reference/architecture-and-state.md`](reference/architecture-and-state.md) | Layering & separation of concerns, ViewModel size/business-logic placement, model/boundary integrity, state & transient effects, DI & object lifetime, navigation & data handling |
| [`reference/ui-and-compose.md`](reference/ui-and-compose.md) | Shared design system & tokens, strings & localization, Compose recomposition/side effects/lists/state observation/API hygiene, accessibility & degraded-state UX |
| [`reference/concurrency.md`](reference/concurrency.md) | Coroutines & dispatchers, cancellation & exception handling, Flow/StateFlow/SharedFlow usage, concurrency & race-condition safety |
| [`reference/data-and-security.md`](reference/data-and-security.md) | Persistence, caching & source-of-truth discipline, security, privacy & trust boundaries |
| [`reference/code-quality-and-tests.md`](reference/code-quality-and-tests.md) | Reusability & file organization, internal API design, static analysis (`ktlint`/`detekt`/lint), testing expectations, observability & diagnosability, documentation |
| [`reference/kmp-and-release.md`](reference/kmp-and-release.md) | Backward compatibility & schema migration safety, rollout & feature isolation, KMP portability & shared-vs-platform concerns |

## Workflow

1. **Scope**: Identify changed feature/module, architectural path, responsibilities, business-logic placement, pattern fit, key risks (security, concurrency, persistence, maintainability), and whether structural architecture is affected.
2. **Audit**: Load matching `reference/*.md` files and evaluate every applicable dimension.
3. **Fix minimally**: Avoid full rewrites unless fundamentally broken. Favor targeted extractions, moving logic to the right layer, fixing threading/error/recomposition/security/race defects, and reusing shared components.
4. **Escalate if structural**: Explicitly state whether `kotlin-project-architecture-review` is needed.
5. **Report** with explicit severity and impact using the output structure below.

## Fix Rules (When Applying Fixes)

Apply only necessary, justified fixes preserving existing architecture and understandable diffs. Avoid unrelated refactors or over-complex abstractions; never weaken security, observability, or testability for brevity. Fix structural issues locally where safe and call out larger architectural follow-ups separately.

## Flag Aggressively

Massive ViewModels; business logic in composables or embedded in ViewModels; raw DTOs in UI; repeated inline mapping; hardcoded strings or raw spacing/styling bypassing design tokens/shared components; unnecessary recompositions or high-tree state collection; blocking main thread; broad exception/cancellation swallowing; unstructured coroutines; refresh/load/submit races; large multi-responsibility files; duplicated shareable UI; competing parallel patterns; insecure token/session handling; sensitive data in logs/analytics; UI-only permission checks; unclear SSOT; brittle parsing/schema assumptions; misuse-prone APIs; hidden transitions or replay-prone transient events; quiet local architecture drift.

## Required Output Structure

1. **High-risk issues**
2. **Security and privacy issues**
3. **Architectural issues**
4. **State/model boundary issues**
5. **Performance issues**
6. **Coroutine/threading/concurrency issues**
7. **Persistence/source-of-truth issues**
8. **UI/design-system/localization issues**
9. **Maintainability issues**
10. **Test gaps**
11. **Suggested fixes**
12. **Optional follow-up refactors**
13. **Whether architecture-review escalation is needed**
