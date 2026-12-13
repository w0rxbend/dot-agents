---
name: understanding-stability-inference
description: 'Explain why the Compose compiler classified a class or composable parameter as stable, runtime, unknown, or unstable. Covers the 12-phase inference algorithm, the five compiler-level stability types (Certain / Runtime / Unknown / Parameter / Combined), generic bitmask encoding (Pair=0b11, ImmutableList=0b1), the Known Stable Constructs registry, and the runtime `$stable: Int` field emitted via `@StabilityInferred`. Use when asked "why is X classified as Y?", when a report shows surprising `runtime stable`, `unknown`, or `unstable` verdicts, with generics, inheritance, cycles, interfaces, or cross-module classes, or when `$stable`, `@StabilityInferred`, separate compilation, or "the compiler thinks my class is unstable but it looks fine" come up.'
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - stability
  - stability-inference
  - compose-compiler
  - runtime-stability
  - stability-inferred
  - generics-stability
  - separate-compilation
  - known-stable-constructs
---

# Understanding Stability Inference

The Compose compiler decides stability with a 12-phase recursive algorithm (`stabilityOf(type)`). Use this skill to explain *why* `<module>-classes.txt` / `<module>-composables.txt` reports a given verdict and predict classifications before running reports.

## When to use / not use

- **Use** for surprising `runtime stable`, `unknown`, or `unstable` verdicts, generics (`Box<T>`, `Pair<A, B>`, `ImmutableList<T>`), cross-module classes (`@StabilityInferred`, `$stable: Int`), recursive trees, Java classes, interfaces, or inheritance.
- **Do NOT use** for mechanical fixes (`var` → `val`, `List` → `ImmutableList`, removing `Flow` params) — use [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md). Generate Compose compiler reports (`build/compose_compiler/*-{classes,composables}.txt`) first if none exist.

## Five compiler stability types

| Type | Meaning |
|---|---|
| `Stability.Certain(stable)` | Compile-time final (`true` = primitives, `String`, `Unit`, functions, enums, `@Stable`/`@Immutable`; `false` = proven unstable). |
| `Stability.Runtime` | Separately compiled class carrying `@StabilityInferred`; call site reads `$stable: Int` (JVM) or mangled `$stableprop` (Native/JS) and ANDs bits against substituted type args. |
| `Stability.Unknown` | Interface, abstract class, or unresolved type. Cannot prove at compile time; runtime falls back to `===` identity. |
| `Stability.Parameter` | Generic type whose stability depends on type arguments via a bitmask. |
| `Stability.Combined` | Aggregate of fields or type args. **Unstable (`Certain(false)`) dominates**; `Unknown` propagates; `Runtime`/`Parameter` defer to runtime. |

## 12-phase algorithm (first match wins)

Walk the type in strict order (full pseudocode in [twelve-phase-algorithm.md](references/twelve-phase-algorithm.md)):

1. **Primitive / `String` / `Unit` / function / suspend function** → `Certain(true)`.
2. **Bare type parameter `T`** → `Parameter(T)` (resolved at call site).
3. **Nullable (`T?`)** → unwrap `?` and recurse.
4. **Inline / `value class`** → recurse on underlying property type.
5. **Cycle detection** → if already on `visited` stack, return conservative `Certain(false)` (guarantees termination).
6. **Annotations (`@Stable`, `@Immutable`, `@StableMarker`)** → `Certain(true)`. `@Immutable` additionally unlocks static-expression promotion and elided equality probes; `@Stable` only promises Snapshot change notification.
7. **Known Stable Constructs registry** (`Pair`, `Triple`, `Result`, `ImmutableList`, `dagger.Lazy`, `ClosedRange`, etc.) → `Parameter(bitmask)`. Full table in [bitmask-encoding.md](references/bitmask-encoding.md).
8. **External config (`stability_config.conf`)** → `Parameter(configBitmask)`.
9. **External module (`@StabilityInferred`)** → `Runtime(bitmask)`. Emits `$stable: Int` on JVM (mangled `$stableprop` on Native/JS). **Not a bug** — defers call-site bitmask resolution to runtime.
10. **Java class** (no config match) → `Certain(false)` (`final` fields lack Kotlin metadata; fix via `stabilityConfigurationFiles`).
11. **Interface / abstract class** → `Unknown` (runtime `===`).
12. **Field-by-field analysis** (linearized hierarchy — inheritance lives here): enums → `Certain(true)`; any `var` or `Certain(false)` field → `Certain(false)`; otherwise `Combined(fields).normalize()`.

## Bitmask encoding preview

In `Container<T0, T1, ...>`, bit `i` set means `Ti` participates in stability:

| Type | Bitmask | Reading |
|---|---|---|
| `kotlin.Pair<A, B>` | `0b11` | `A` and `B` affect stability |
| `kotlin.Triple<A, B, C>` | `0b111` | all three affect stability |
| `kotlinx.collections.immutable.ImmutableList<E>` | `0b1` | `E` affects stability |
| `java.math.BigInteger` | `0b0` | unconditionally stable |

Full call-site bitmask math, registry table, and JVM/Native/JS codegen live in [bitmask-encoding.md](references/bitmask-encoding.md).

## Common diagnostic patterns

### Cross-module `Box<String>` reports `runtime stable`

```kotlin
// Library module: Phase 12 finds value: T -> Phase 2 Parameter -> emits @StabilityInferred(parameters = 0b1) + $stable: Int
class Box<T>(val value: T)
// App module: Phase 9 reads @StabilityInferred; T = String (Certain(true)) satisfies bit 0 -> BoxRow is skippable
@Composable fun BoxRow(box: Box<String>) { Text(box.value) }
```

- **WRONG mental model:** "`runtime stable` is an unstable bug or expensive."
- **RIGHT mental model:** Separate compilation lacks dependency ASTs. Cost is a single `$stable` Int load + bitwise AND at the call site — far cheaper than an unskipped recomposition.

### `@Immutable` vs `@Stable` on unchanging data

```kotlin
// WRONG — forfeits static-expression promotion at constant call sites
@Stable data class Coordinates(val lat: Double, val lng: Double)

// RIGHT — promises immutability; enables static hoisting and stronger optimizer elision
@Immutable data class Coordinates(val lat: Double, val lng: Double)
```

### Recursive tree (`Node(val id: String, val children: List<Node>)`)

1. With `List<Node>`: Phase 11 (`List` interface) returns `Unknown`.
2. With `ImmutableList<Node>`: Phase 7 (`0b1`) recurses into `Node` → Phase 5 cycle detection returns conservative `Certain(false)` (`unstable`).
3. Add `@Immutable` on `Node` + `ImmutableList<Node>`: Phase 6 short-circuits on the initial call to `Certain(true)` before Phase 12 recurses, and `ImmutableList` ensures the contract actually holds.

```kotlin
// WRONG — breaks contract because List can be backed by mutable ArrayList (silent missed recompositions)
@Stable data class Node(val id: String, val children: List<Node>)

// RIGHT — honors contract and short-circuits cycle at Phase 6
@Immutable data class Node(val id: String, val children: ImmutableList<Node>)
```

### `Set<String>` vs `ImmutableSet<String>`

```kotlin
// WRONG — kotlin.collections.Set hits Phase 11 -> Unknown (non-skippable / === fallback)
@Composable fun TagRow(tags: Set<String>) { /* ... */ }

// RIGHT — ImmutableSet hits Phase 7 registry (0b1); String is Certain(true) -> stable
@Composable fun TagRow(tags: ImmutableSet<String>) { /* ... */ }
```

## Rules

- **MUST** explain *why* a type got its verdict (naming the phase and stability type) before proposing structural edits.
- **MUST** clarify that `runtime stable` is normal for separately compiled/generic types, not a bug.
- **MUST** distinguish `Stability.Unknown` (cannot prove; runtime `===`) from `Stability.Certain(false)` (`Unstable`; proven unstable).
- **MUST NOT** recommend `@Stable`/`@Immutable` unless the mutation/equality contract is guaranteed.
- **PREFERRED:** walk generic bitmasks bit-by-bit (e.g., `Pair<String, List<Foo>>`: bit 0 `String` = Stable, bit 1 `List` = Unknown → `Unknown`) and cite Compose compiler source files (`Stability.kt`, `KnownStableConstructs.kt`, `ClassStabilityTransformer.kt`, `StabilityConfigParser.kt`, `StabilityInferencer.kt`).

## Verification

- [ ] Predicted stability type (`Certain` / `Runtime` / `Unknown` / `Parameter` / `Combined`) and winning phase (1–12) match the compiler report.
- [ ] `runtime stable` explained via `@StabilityInferred(parameters = ...)` + `$stable: Int` (or `$stableprop` on Native/JS).
- [ ] `List`/`Set`/`Map` identified as `Unknown` interfaces (Phase 11), not `Unstable`.
- [ ] No `@Stable`/`@Immutable` suggested without verifying the contract holds.

## References

- [twelve-phase-algorithm.md](references/twelve-phase-algorithm.md) — pseudocode for Phases 1–12, field analysis, normalization, and worked traces.
- [bitmask-encoding.md](references/bitmask-encoding.md) — Known Stable Constructs registry, call-site bitmask math, `@StabilityInferred`, `$stable` (JVM), and `$stableprop` (Native/JS).
- Android Developers — Stability overview: https://developer.android.com/develop/ui/compose/performance/stability
- skydoves/compose-stability-inference: https://github.com/skydoves/compose-stability-inference
