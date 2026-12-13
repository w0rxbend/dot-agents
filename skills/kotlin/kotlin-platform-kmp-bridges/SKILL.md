---
name: kotlin-platform-kmp-bridges
description: Use when designing, implementing, or reviewing platform-specific integrations in KMP projects, including source-set placement, hierarchical sharing, expect/actual usage, platform API access, and shared-to-native abstraction boundaries.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.2.0"
---

# Kotlin Multiplatform Platform Bridges

Keep platform code at the edges, maximize valid sharing via the source-set hierarchy, start from the least specialized mechanism (do **not** default to `expect`/`actual`), and keep shared-to-native boundaries testable. Be direct and practical—do not praise a bridge just because it works on one platform.

## Review Dimensions (`**bold**` = flag aggressively)

| Dimension | Standard | Flag as Concern |
|---|---|---|
| **1. Sharing-first placement** | Highest valid shared source set first: `commonMain` (all targets) -> intermediate source sets (target subsets) -> platform source sets only when APIs/behavior genuinely differ. | **Platform-specific APIs in `commonMain`**; premature splits; duplicated logic in platform source sets; underused `commonMain`. |
| **2. Intermediate source sets** | Share logic, platform-family deps, and `actual` impls across similar targets (e.g., `iosMain` across iOS targets). | **Duplicating identical bridge/`actual` code across `iosX64Main`, `iosArm64Main`, `iosSimulatorArm64Main`** instead of `iosMain`; ignoring intermediate source sets. |
| **3. Default vs manual hierarchy** | Use Kotlin's default hierarchy template unless custom wiring is truly needed. Explicit `dependsOn()` edges cancel the default template unless deliberately reapplied/opted out. | **Manual `dependsOn()` graphs covering default cases**; custom hierarchy adding opaque build complexity without clear benefit. |
| **4. Library before bridge** | Check existing multiplatform libraries first; use Kotlin/Native bundled platform libraries (Foundation, UIKit, POSIX) directly in native shared source sets before writing custom bridges. | Bespoke bridges duplicating well-covered multiplatform deps, stdlib, or platform libraries without added value. |
| **5. Mechanism choice** | Match problem size: common interfaces + injected impls for substantial/multi-impl/testable deps; platform entry-point wiring when startup is controlled; narrow `expect`/`actual` functions/properties for small access points; DI for larger graphs. | `expect`/`actual` for complex object graphs cleaner as interfaces; platform impls hard-wired deep in shared code; mechanism hindering testing/replacement. |
| **6. `expect`/`actual` correctness** | `expect` in common code with **no** implementation; matching `actual` for every required target; identical package and signatures; `actual` in highest valid intermediate source set. | **Missing or mismatched `actual` declarations**; impl in `expect`; package/signature mismatch; per-target `actual` duplication. |
| **7. `expect`/`actual` class overuse** | Prefer interfaces, functions, properties, or factories. `expect`/`actual` overall is stable, but non-annotation `expect` *classes* are heavier (Kotlin 2.0+ requires matching `actual` classes, not `typealias`, with matching members) and carry Beta/stability tradeoffs—verify current Kotlin docs. | **`expect`/`actual` classes where interfaces or factories suffice**; locking each target to one impl or blocking fakes via class actualization. |
| **8. Shared contract quality** | Small, purposeful common contracts modeling app capabilities behind stable surfaces. | **Shared contracts shaped around SDK quirks** or exposing Android/iOS/vendor terminology. |
| **9. Entry-point wiring** | Platform startup (`MainActivity.onCreate()`, `Application.onCreate()`, iOS `main.kt`/entry point, desktop `main()`) constructs concrete platform impls and injects them into shared code (constructor, factory, or DI). Keep registration, lifecycle, packaging, and SDK wiring outside shared logic. | **Platform bootstrapping hidden inside common code**; duplicated entry-point wiring; platform lifecycle/setup leaking into common logic. |
| **10. Native/vendor leakage** | Wrap SDK types and callbacks at the platform edge into app-owned interfaces and models. | **Platform/vendor SDK types or callback shapes leaking into shared business logic**. |
| **11. Platform-family APIs** | Access family-wide APIs (e.g., `iosMain`, Apple/native groupings) from intermediate source sets after verifying API availability across all targets in that subset. | Pushing family-wide code to per-target source sets; using intermediate source sets without validating cross-target API availability. |
| **12. Testability & replaceability** | Test common code against interfaces/narrow factories with easy fakes—no forced full-platform E2E runs; allow multiple impls per platform when useful. | **Bridge choices making fakes/testing hard**; bridge logic testable only end-to-end; tight coupling to one concrete impl style. |

## Severity Framework

- **High** (architectural drift / invalid coupling): platform APIs in `commonMain`; missing `actual`s; mismatched `expect`/`actual` packages; large feature logic in bridges; per-target duplication instead of intermediate source sets.
- **Medium** (maintenance cost): `expect`/`actual` overuse over interfaces; unjustified manual hierarchy; weak entry-point wiring; vendor/native terms in shared contracts.
- **Low** (refinement): unclear capability naming; intermediate source set deferrable to later; factories that can be simplified.

## Required Output Format

1. **Bridge summary** — shared contracts, source-set placement, hierarchy, `expect`/`actual`, entry-point wiring, native boundaries.
2. **What is structurally sound** — concrete strengths only.
3. **Issues by review dimension** — all 12 dimensions above.
4. **Severity** — high / medium / low per issue.
5. **Concrete recommendations** — exact source-set moves, hierarchy simplifications, `expect`/`actual` -> interface/factory replacements, `actual` moves to intermediate source sets, entry-point wiring moves.
6. **Suggested target structure** — proposed common / intermediate / platform split if useful.
7. **Open risks** — migration cost, hierarchy/build impact, platform constraints to validate.

## References

- Share code on platforms: https://kotlinlang.org/docs/multiplatform/multiplatform-share-on-platforms.html
- Expected & actual declarations: https://kotlinlang.org/docs/multiplatform/multiplatform-expect-actual.html
- Platform-specific APIs: https://kotlinlang.org/docs/multiplatform/multiplatform-connect-to-apis.html
- Hierarchical project structure: https://kotlinlang.org/docs/multiplatform/multiplatform-hierarchy.html
- Kotlin releases & stability: https://kotlinlang.org/docs/releases.html
