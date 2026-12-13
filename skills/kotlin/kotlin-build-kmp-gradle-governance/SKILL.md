---
name: kotlin-build-kmp-gradle-governance
description: Use when reviewing or designing Gradle build structure for KMP projects — shared build logic, convention plugins, version catalogs, Android KMP plugin usage, source-set configuration, and module dependency hygiene.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.0.0"
---

# Kotlin Multiplatform Gradle Governance

Review or design KMP Gradle builds against official Android, Gradle, and KMP docs. Do **not** embed stack-specific assumptions (DI, DB/persistence, obfuscation, config-gen, CI, or fixed version matrices) as universal baseline unless explicitly requested.

## Review Dimensions (`**bold**` = flag aggressively)

| Dimension | Standard | Flag as Concern |
|---|---|---|
| **1. Shared build logic** | Centralize repeated Android/Kotlin/publishing config so module scripts hold only module-unique config. | **Repeated Gradle config across modules**; drifting plugin/compiler settings; scattered build logic; **no `build-logic/` or `buildSrc/` in a large modular project**. |
| **2. Convention plugins** | Group by module role (`android-library`, `kmp-library`, `app`); configure existing plugins cleanly without opaque magic; keep stack choices (DI, obfuscation) opt-in. Prefer explicit included build (`includeBuild("build-logic")` in `settings.gradle`, per *Now in Android*) for better caching, IDE support, and isolation; `buildSrc/` is simpler but rebuilds on every sync even when unchanged and is harder to migrate away from. | Dumping-ground conventions; heavy repeated setup left in modules; stack choices baked into baseline; `buildSrc/` sync slowdowns in large projects without migration plan. |
| **3. Version catalogs** | Centralize library/plugin coordinates and versions with consistent aliases. | Repeated version literals; coordinate drift; inconsistent catalog adoption undermining governance. |
| **4. KMP source sets** | Add shared deps to shared source sets and platform-only deps to platform source sets; stay valid as targets grow. | **Platform-only deps in `commonMain`**; `commonMain` as dumping ground; single-platform assumptions applied globally. |
| **5. Android KMP target** | Use official `com.android.kotlin.multiplatform.library` plugin (verify AGP compatibility); isolate Android config from target-agnostic KMP logic. | Android config mixed into shared logic; unofficial baseline patterns without justification; obscured Android vs KMP boundary. |
| **6. Dependency hygiene** | Clear module purpose; minimal public API; default to `implementation` over `api` unless consumers need exposed types; intentional dependency direction. | **Excessive `api` exposure**; `shared`/`core`/`common` dumping grounds; weak boundaries failing to protect architecture. |
| **7. Plugin & repo governance** | Centralize `pluginManagement` and repository declarations. | **Ad hoc per-module repositories**; scattered plugin resolution; reproducibility relying on hidden local config. |
| **8. Stack neutrality** | Keep baseline generic; make DI, DB, obfuscation, config-gen, and CI opt-in. | **Stack-specific tools or samples presented as universal KMP baseline**. |
| **9. Version & compatibility** | Keep advice structural, not hard-coded version floors; pin AGP, KGP, and Kotlin versions in catalogs. | **Stale version rules treated as timeless guidance**; unpinned AGP/KGP/Kotlin versions; unverified compatibility claims. |

When asked for current version compatibility, point to:
- KGP/AGP matrix: https://kotlinlang.org/docs/gradle-configure-project.html#apply-the-plugin
- AGP releases: https://developer.android.com/build/releases/gradle-plugin
- Kotlin releases: https://kotlinlang.org/docs/releases.html

## Required Output Format

1. **Build structure summary** — root build, module/`build-logic` layout, plugin/dependency management.
2. **What is structurally sound** — concrete strengths only.
3. **Issues by dimension** — shared build logic, convention plugins, version catalogs, source sets, Android KMP integration, dependency hygiene, plugin/repo governance, stack leakage, version/compatibility risk.
4. **Severity** — high / medium / low per issue.
5. **Concrete recommendations** — exact moves to convention plugins/catalogs, source-set fixes, API narrowing, opt-in stack isolation.
6. **Suggested target structure** — proposed `build-logic/`, catalog, and module dependency layout if useful.
7. **Open risks** — migration cost, likely breakage points, compatibility checks needed.

## References

- Android Modularization Patterns: https://developer.android.com/topic/modularization/patterns
- Gradle Convention Plugins: https://docs.gradle.org/current/userguide/implementing_gradle_plugins_convention.html
- Gradle Version Catalogs: https://docs.gradle.org/current/userguide/version_catalogs.html
- KMP project structure & source sets: https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html
- KMP DSL reference: https://www.jetbrains.com/help/kotlin-multiplatform-dev/multiplatform-dsl-reference.html
- Android KMP plugin: https://developer.android.com/kotlin/multiplatform/plugin
