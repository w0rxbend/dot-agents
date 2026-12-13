---
name: kotlin-project-modularization
description: Use when designing, reviewing, or refactoring module boundaries in KMP or Android projects — feature, data, app, and common modules, dependency direction, visibility control, and granularity.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.1.0"
---

# Kotlin Multiplatform Modularization

Strict guide for designing, reviewing, and refactoring module boundaries in KMP and Android projects.

## Goals & Defaults

Modularization must earn its keep by improving **reusability, strict visibility control, scalability (local changes), clear ownership, encapsulation, isolated testability, and Gradle build performance (parallelism, caching, incremental builds)**. Never modularize for aesthetics—be skeptical if a split does not improve these outcomes.

Default architecture: clear-purpose modules, narrow public APIs, hidden internals, obvious feature ownership, shared code extracted only when genuinely reused, and the lightest module type that fits (`kotlin("multiplatform")` or `kotlin("jvm")` over Android library modules when Android packaging is unnecessary).

## Module Types

| Type | Contents & Role | Public API & Deps | Flag When |
|---|---|---|---|
| **Data** | Domain-oriented repositories, data sources, models; owns domain data & business logic | Expose repositories; hide data sources internally | Exposes transport/persistence details; thin pass-through repos; bundles unrelated domains |
| **Feature** | Isolated user-visible capability (screen or closely related flow); UI + ViewModel/state holder | Depends on data/common modules; obvious ownership from name/content | Feature scattered across unrelated modules; hosts cross-cutting concerns; broad/direct feature-to-feature deps |
| **App** | Application entry point and root navigation; separate app modules per device type when dependencies diverge | Depends on feature modules | Owns feature business logic; mixes diverging device/platform concerns; oversized dumping container |
| **Common / Core** | Cross-cutting code reused by many modules (design system, analytics, networking infra); not one app layer | Small, focused, stable API | Accumulates unrelated responsibilities; premature extraction; acts as a backdoor weakening feature boundaries |

## Review Dimensions

1. **Module purpose clarity** — Can it be described in one sentence (domain, feature, entry point, or shared capability) so a new developer understands why it exists? **Flag**: vague names, mixed unrelated purposes, folder-convenience splits.
2. **Dependency direction** — Flow `app → feature → data/common`; shared infra flows inward without coupling features. **Flag**: cyclic feature dependencies, lower layers depending on UI/app, unclear or brittle graph edges.
3. **Visibility control** — Hide internals aggressively with `internal`/`private`; expose only the intended contract. **Flag**: everything public by default, leaking data sources/mappers/internals, boundaries that do not enforce encapsulation.
4. **Granularity** — Match module count to codebase size and complexity; avoid the three Android modularization pitfalls: **too fine-grained** (overhead, build complexity, boilerplate), **too coarse-grained** (mini-monoliths losing modular benefits), and **too complex** (overhead > benefit). **Flag**: exploding module count without boundary value, giant multi-feature modules, builds harder to reason about than code.
5. **Feature ownership cohesion** — Keep feature UI, state holder, and coordination together so feature work stays local. **Flag**: single feature edits touching many unrelated modules, broad technical slicing hiding ownership, split partial ownership with no leader.
6. **Data ownership cohesion** — Align data modules to meaningful domains with hidden data sources. **Flag**: one module per endpoint without domain cohesion, exposed source internals, arbitrary splitting of one domain across modules.
7. **Common-module discipline** — Reduce redundancy, never centralize chaos; code must be genuinely reused by multiple consumers. **Flag**: dumping ground for unclear ownership, premature generalization of feature code, single-feature changes forcing common-module edits.
8. **App-entry-point discipline** — Compose features and host root navigation (or top-level integration) only; separate device-specific entry points when requirements differ. **Flag**: app module acting as a giant business-logic orchestrator or mixing diverging device/platform concerns.
9. **Build and dependency hygiene** — Prefer `implementation` by default; limit transitive exposure to preserve isolated rebuilds and tests. **Flag**: overusing `api`, leaking implementation deps through public surfaces, small edits triggering wide rebuilds.
10. **Lightest correct module type** — Avoid Android library overhead (resources, assets, manifest, AGP) unless genuinely needed:
    - `kotlin("multiplatform")`: shared KMP code targeting multiple platforms (Android, iOS, desktop, web).
    - `kotlin("jvm")`: pure JVM logic needing neither Android packaging nor multiplatform (e.g., build-logic, server).
    - `com.android.library`: Android-only code needing Android resources, assets, or manifest.
    - `com.android.application`: app entry points only.
    **Flag**: Android library modules used by default where KMP multiplatform or plain JVM modules fit; shared KMP logic trapped in Android-only modules; AGP/resource overhead mismatched to module role.
11. **Testability** — Narrow module APIs should be cleanly fakeable/mockable, keeping business logic testable at module scope rather than app scope. **Flag**: modularization that does not improve isolation, simple flows requiring app-wide integration tests, overly broad/unclear module contracts.

## Severity & Anti-Patterns

- **High** (structural breakage): cyclic dependencies; modules with no clear purpose; app modules owning feature/business internals; data modules exposing data-source internals; common/core/shared dumping grounds; broad feature-to-feature dependencies.
- **Medium** (maintenance/build cost): granularity slightly too fine (overhead) or too coarse (mini-monoliths); overuse of `api`; weak ownership boundaries; feature logic spread across too many modules; Android library modules used where KMP multiplatform or plain Kotlin/JVM modules suffice.
- **Low** (worth improving): naming obscures intent; common module that could split later; slightly awkward but understandable feature boundary.

## Required Output Format

Be direct and practical. Never praise modularization just because many modules exist; state clearly why weak boundaries fail.

1. **Modularization summary**: current module types, dependency direction, entry-point modules, shared/common modules.
2. **What is structurally sound**: concrete strengths only.
3. **Issues by review dimension**: module purpose; dependency direction; visibility control; granularity; feature ownership; data ownership; common-module discipline; app-entry-point discipline; build/dependency hygiene; Android vs plain Kotlin/KMP module choice; testability.
4. **Severity for each issue**: `high` / `medium` / `low`.
5. **Concrete recommendations**: exact module moves/merges, splits/consolidations, APIs to mark `internal`, dependency-direction fixes, and Android-to-KMP/JVM conversions.
6. **Suggested target structure**: proposed module graph if useful.
7. **Open risks**: migration cost, build impact, rollout and compatibility concerns.

## References

- Android modularization guide: https://developer.android.com/topic/modularization
- Android modularization patterns: https://developer.android.com/topic/modularization/patterns
- Kotlin Multiplatform DSL reference: https://www.jetbrains.com/help/kotlin-multiplatform-dev/multiplatform-dsl-reference.html
