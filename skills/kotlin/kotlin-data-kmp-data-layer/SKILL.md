---
name: kotlin-data-kmp-data-layer
description: Use when implementing or reviewing KMP data layers, including repositories, data sources, source-of-truth design, API exposure, conflict resolution, error handling, and main-safe data operations.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.1.0"
---

# Kotlin Multiplatform Data Layer

Enforce strict KMP data-layer architecture: meaningful repositories, explicit data ownership, single source of truth (SSOT), main-safe immutable APIs, and upper layers insulated from transport/persistence details.

## Review & Implementation Dimensions (`**bold**` = flag aggressively)

| Dimension | Standard | Flag as Concern |
|---|---|---|
| **1. Data-layer scope** | Own application data and ownership business logic (creation, storage, reconciliation, change tracking)—not just HTTP wrapping. | Treated as raw HTTP wrapper; ownership rules leaking upward; overly thin repositories adding no coordination. |
| **2. Repository role** | Entry point to data layer: expose data, centralize mutations, resolve multi-source conflicts in one place, abstract data sources, hold coordination logic. | **Endpoint-mirroring repositories**; exposed transport details; upper layers coordinating local/remote sources or duplicating conflict resolution. |
| **3. Data-source role** | One source per class (network, DB, file, or in-memory). Only repositories depend on data sources. | **Upper layers (ViewModels, presenters, use cases, UI) calling data sources directly**; one source mixing unrelated storage/transport concerns. |
| **4. Source of truth** | One explicit SSOT per repository; serve exposed data from it, write consistently to it, reconcile multi-source updates back into it. Prefer local DB (offline-first) or bounded in-memory cache. | **No explicit SSOT or multiple writable authorities**; implicit/unstable SSOT; UI consuming remote responses directly over canonical local state. |
| **5. API shape** | `suspend` for one-shot CRUD; `Flow` for updates over time; consistent across similar repositories. | Upper-layer polling for streaming data; long-lived streams for one-shot ops; **inconsistent API shapes**. |
| **6. Immutability** | Expose immutable models and collections safe for concurrent cross-layer use. | **Mutable data or collections exposed from repositories**; callers mutating repository-owned state. |
| **7. Main-safety & threading** | Safe to call from main thread; shift file/DB/network/heavy filtering internally. **Android/JVM:** `Dispatchers.IO` (or equivalent). **Kotlin/Native (iOS/macOS):** Kotlin 1.7.20+ new memory model removed old frozen-object limits (coroutines behave like JVM), but main-thread-only SDKs (e.g., UIKit) still require discipline at the platform edge, not in shared logic. | **Blocking/expensive work forced onto callers**; undispatched blocking calls; inconsistent/undocumented cross-target policy; outdated frozen-object assumptions. |
| **8. Error handling** | One consistent model: official guidance allows succeeding or throwing (`try/catch` for `suspend`, `catch` for `Flow`). Use custom domain exceptions when meaning matters; result wrappers only if deliberately standardized. | **Silent error swallowing**; per-repo ad hoc failure contracts; string error models; indistinguishable failure cases. |
| **9. Naming & ownership** | Name repositories after owned data (not storage/transport tech); name data sources after data + source type. | Names obscuring ownership/boundaries or coupling callers to storage technology. |
| **10. Upper-layer insulation** | UI, state holders, and domain depend only on repository contracts so storage/network swaps stay localized. | **Transport payloads or persistence schemas leaking into UI/state holders**; storage/network changes rippling across layers. |
| **11. Testability** | Isolate coordination, pure mappers, SSOT behavior, conflict resolution (with fakes), and error paths for unit tests. | Hidden globals; implicit untestable SSOT; coordination testable only via large integration suites. |

## Required Output Format

1. **Data-layer summary** — repositories, data sources, SSOT design, API shape.
2. **What is structurally sound** — concrete strengths only.
3. **Issues by dimension** — data-layer scope, repository role, data-source role, SSOT, API shape, immutability, main-safety, error handling, naming/ownership, upper-layer insulation, testability.
4. **Severity** — high / medium / low per issue.
5. **Concrete recommendations** — exact repo/source restructuring, SSOT, API-shape, and threading/error fixes.
6. **Suggested target structure** — proposed repository/data-source layout if useful.
7. **Open risks** — migration cost, compatibility concerns, remaining ambiguity.

## References

- Android data layer: https://developer.android.com/topic/architecture/data-layer
- Android architecture recommendations: https://developer.android.com/topic/architecture/recommendations
- KMP project structure: https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html
- Kotlin coroutines: https://kotlinlang.org/docs/coroutines-overview.html
