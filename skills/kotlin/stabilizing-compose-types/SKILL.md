---
name: stabilizing-compose-types
description: Fix unstable Jetpack Compose types identified in compiler reports. Covers the three-tier strategy — restructure to truly stable (val + immutable fields), annotate owned source with @Immutable or @Stable (including static expression promotion), and use stabilityConfigurationFiles for third-party or Java types — plus kotlinx.collections.immutable for List/Set/Map, runtime-annotation / compose-stable-marker for pure-Kotlin modules, and the StableHolder escape hatch. Use when stabilizing a User/domain class, List parameter, java.time.LocalDateTime, Flow parameter, or unstable params from Compose compiler reports.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - stability
  - immutable
  - stable-marker
  - kotlinx-collections-immutable
  - stability-configuration-file
  - strong-skipping
---

# Stabilizing Compose Types — Three Tiers, In Order

Once Compose compiler reports (`composables.txt` / `classes.txt`) identify unstable types, fix them in strict waterfall order: **(1)** structural rewrite to truly stable (`val` + immutable fields), **(2)** `@Immutable` or `@Stable` on owned source honoring the contract, **(3)** `stabilityConfigurationFiles` for third-party/Java types. **Never invert this order** — annotations and config entries are contracts, not magic spells; violating them silently drops recompositions.

## When to use / not use

- **Use** when compiler reports flag `unstable` params, when stabilizing domain classes, `List`/`Set`/`Map`, `java.time.*`, or third-party types, or when `@TraceRecomposition` shows recompositions from freshly allocated args.
- **Do NOT use** before running Compose compiler reports (`reportsDestination`), for wrong-phase state reads (see [deferring-state-reads](../deferring-state-reads/SKILL.md)), for `derivedStateOf` issues (see [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md)), or to annotate `Flow<T>` as stable (collect upstream instead — see [collecting-flows-safely](../collecting-flows-safely/SKILL.md)). For *why* the compiler classified a type, see [understanding-stability-inference](../understanding-stability-inference/SKILL.md).

## Prerequisites

- Kotlin **2.0.0+** with `org.jetbrains.kotlin.plugin.compose` (Strong Skipping default ON since 2.0.20).
- Pure-Kotlin / data modules without `compose-runtime`: depend on `compileOnly("androidx.compose.runtime:runtime-annotation:<version>")` (official, preferred) or legacy `com.github.skydoves:compose-stable-marker` to access `@Immutable` / `@Stable` / `@StableMarker`.
- Tier-3 config: Compose Compiler **1.5.5+** for `stabilityConfigurationFiles` (plural).

## Three-tier decision waterfall

### Tier 1 — Restructure to truly stable (owned source)

Convert mutable `var` fields to `val` and replace standard collection interfaces (`List`, `Set`, `Map`) with `kotlinx.collections.immutable` (`ImmutableList`, `ImmutableSet`, `ImmutableMap`, built via `persistentListOf()`/`.toImmutableList()`). The compiler ships a known-stable bitmask `0b1` for `kotlinx.collections.immutable` and enforces immutability via the type system.

```kotlin
// WRONG — `var` doesn't notify Compose; `Set<String>` interface has Unknown stability
data class Snack(var name: String, val tags: Set<String>)

// RIGHT — structurally stable; ImmutableSet has known-stable bitmask 0b1
@Immutable
data class Snack(val name: String, val tags: ImmutableSet<String> = persistentSetOf())
```

### Tier 2 — `@Immutable` vs `@Stable` (owned source)

- **`@Immutable`** (prefer whenever eligible): every property is `val`, every nested type is immutable, and `equals()` is structural. Enables **static expression promotion** — when all constructor arguments are compile-time constants, the compiler hoists the instance to a singleton, deduplicates lambda captures, promotes compile-time defaults, and marks the parameter `@static` in `composables.txt`.
- **`@Stable`**: values may mutate, **only** if all observable mutations notify Compose via Snapshot state (`mutableStateOf`, `mutableStateListOf`) and `equals()` is consistent.

```kotlin
// RIGHT — @Immutable enables static expression promotion (prefer over @Stable here)
@Immutable
data class ThemeColors(val primary: Color, val onPrimary: Color, val background: Color)

// RIGHT — @Stable: mutable but backed by Snapshot state
@Stable
class CartState {
    var total: Money by mutableStateOf(Money.ZERO)
    val lines: SnapshotStateList<Line> = mutableStateListOf()
}
```

### Tier 3 — `stabilityConfigurationFiles` (third-party / Java types)

Use for unowned immutable types (`java.time.*`, third-party SDKs). Wire via plural `stabilityConfigurationFiles.add(...)` (legacy singular `stabilityConfigurationFile` is `@Deprecated`). Full grammar in [stability-config-syntax.md](references/stability-config-syntax.md).

```kotlin
// build.gradle.kts
composeCompiler {
    stabilityConfigurationFiles.add(
        rootProject.layout.projectDirectory.file("stability_config.conf")
    )
}
```

```text
# stability_config.conf
java.time.LocalDateTime
java.time.LocalDate
com.example.thirdparty.**
```

```kotlin
// WRONG — forcing @Stable on a mutable wrapper breaks the contract (silent missed recompositions)
@Stable class DateWrapper(var date: LocalDateTime)

// RIGHT — whitelist immutable JDK type in stability_config.conf
@Immutable data class Order(val placedAt: LocalDateTime, val total: Money)
```

### Escape hatch — `StableHolder<T>`

When Tiers 1–3 don't fit, wrap the type in a stable holder delegating `equals`/`hashCode` (only when `item` is not mutated in place):

```kotlin
@Stable
class StableHolder<T>(val item: T) {
    override fun equals(other: Any?) = other is StableHolder<*> && other.item == item
    override fun hashCode() = item?.hashCode() ?: 0
}
```

## Common anti-patterns

### Passing `Flow<T>` to composables

`Flow` is an unstable cold producer with no observable identity — never annotate it stable; collect upstream with `collectAsStateWithLifecycle()` (see [collecting-flows-safely](../collecting-flows-safely/SKILL.md)).

```kotlin
// WRONG — Flow cannot skip; collectAsState keeps collecting in background
@Composable fun Detail(productFlow: Flow<Product>) {
    val product by productFlow.collectAsState(initial = null)
}

// RIGHT — collect at the route and pass the resolved immutable value
@Composable fun DetailRoute(vm: DetailViewModel = viewModel()) {
    val product by vm.product.collectAsStateWithLifecycle()
    Detail(product = product)
}
@Composable fun Detail(product: Product?) { /* ... */ }
```

### Wrapping inline composables (`Row`/`Column`/`Box`)

`Row`, `Column`, and `Box` are `inline` — they are not restartable/skippable. Wrapping them in a new composable to "force" skippability changes restart scopes without fixing the unstable parameter. Fix the parameter type instead.

## Rules

- **MUST NOT** annotate `@Stable`/`@Immutable` or whitelist in `stability_config.conf` unless the contract holds (no unnotified mutation, structural `equals`).
- **MUST** prefer `@Immutable` over `@Stable` whenever all properties are `val` of immutable types.
- **MUST** prefer `kotlinx.collections.immutable` over whitelisting `kotlin.collections.*` in `stability_config.conf`.
- **MUST NOT** pass `Flow<T>` as a composable parameter or wrap inline composables (`Row`/`Column`/`Box`) to mask unstable parameters.
- **PREFERRED:** `stabilityConfigurationFiles.add(...)` (plural) for unowned types; `androidx.compose.runtime:runtime-annotation` (`compileOnly`) for pure-Kotlin/data modules.

## Verification

- [ ] Re-run release build with `composeCompiler { reportsDestination = ... }`.
- [ ] Target parameters in `composables.txt` and classes in `classes.txt` now report `stable` or `runtime` (no targeted `unstable` left).
- [ ] Every `stability_config.conf` entry and `@Stable`/`@Immutable` type audited for hidden `var`s or unnotified mutation.
- [ ] `@TraceRecomposition` (`skydoves/compose-stability-analyzer`) confirms recomposition counts drop as expected.

## References

- Android Developers — Fix stability: https://developer.android.com/develop/ui/compose/performance/stability/fix
- Ben Trengrove — Stability Explained: https://medium.com/androiddevelopers/jetpack-compose-stability-explained-79c10db270c8
- kotlinx.collections.immutable: https://github.com/Kotlin/kotlinx.collections.immutable
- Grammar & worked examples: [stability-config-syntax.md](references/stability-config-syntax.md)
