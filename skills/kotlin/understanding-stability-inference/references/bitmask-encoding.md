# Bitmask Encoding for Generic Stability

Companion to [understanding-stability-inference](../SKILL.md) and [twelve-phase-algorithm.md](twelve-phase-algorithm.md). Covers generic stability bitmasks, the Phase 7 registry, `@StabilityInferred`, and runtime `$stable` / `$stableprop` evaluation.

## Bitmask representation

For `Container<T0, T1, ...>`, bit `i` set (`1`) means `Ti` participates in equality/stability; bit `i` cleared (`0`) means `Ti` does not (e.g., phantom or never compared):

```text
0b000  No type argument affects stability (unconditionally stable)
0b001  Only T0 affects stability
0b010  Only T1 affects stability
0b011  T0 and T1 affect stability
0b101  T0 and T2 affect stability; T1 ignored
0b111  All three affect stability
```

## Known Stable Constructs registry (Phase 7)

Hard-coded in `KnownStableConstructs.kt`. Hits return `Stability.Parameter(type, bitmask)`:

| Class | Bitmask | Participating params |
|---|---|---|
| `kotlin.Pair<A, B>` | `0b11` | `A`, `B` |
| `kotlin.Triple<A, B, C>` | `0b111` | `A`, `B`, `C` |
| `kotlin.Result<T>` | `0b1` | `T` |
| `kotlin.ranges.ClosedRange<T>` | `0b1` | `T` |
| `kotlin.ranges.ClosedFloatingPointRange<T>` | `0b1` | `T` |
| `kotlin.coroutines.EmptyCoroutineContext` | `0b0` | none |
| `kotlinx.collections.immutable.ImmutableList<E>` | `0b1` | `E` |
| `kotlinx.collections.immutable.ImmutableSet<E>` | `0b1` | `E` |
| `kotlinx.collections.immutable.ImmutableMap<K, V>` | `0b11` | `K`, `V` |
| `kotlinx.collections.immutable.PersistentList<E>` | `0b1` | `E` |
| `dagger.Lazy<T>` | `0b1` | `T` |
| `java.util.Comparator<T>` | `0b1` | `T` |
| `java.util.Locale` | `0b0` | none |
| `java.math.BigInteger` | `0b0` | none |
| `java.math.BigDecimal` | `0b0` | none |

## Call-site evaluation

```text
Stability.Combined(for i in 0..n where bit_i(B) == 1: stabilityOf(Ti)).normalize()
```

- **`Pair<String, List<Foo>>`** (`0b11`): `String` = `Certain(true)`, `List<Foo>` = `Unknown` (Phase 11) → `Unknown` (runtime `===`).
- **`ImmutableList<String>`** (`0b1`): `String` = `Certain(true)` → `Certain(true)` (compile-time skippable).
- **`BigInteger`** (`0b0`): empty `Combined` → `Certain(true)` (unconditionally stable).

## Cross-module `@StabilityInferred` & runtime fields

For user-defined generic/parameterized classes, `ClassStabilityTransformer.kt` emits `@StabilityInferred(parameters = <bitmask>)` on the class declaration so downstream modules resolve it in Phase 9 without dependency source ASTs:

```kotlin
@StabilityInferred(parameters = 0b1)
class Box<T>(val value: T)
```

If a dependency lacks `@StabilityInferred` (older Compose compiler or Java bytecode), Phase 9 falls back to bitmask `0` / runtime-unstable. Fix by recompiling the dependency with a modern Compose compiler or whitelisting it in `stability_config.conf` (Phase 8 runs before Phase 9).

### JVM (`$stable: Int`) vs Native / JS (`$stableprop`)

- **JVM:** `ClassStabilityTransformer.kt` synthesizes a `public static final $stable: Int` field directly on the class (high bits reserved `0`, low bits = bitmask matching `@StabilityInferred(parameters = ...)`). Call sites emit inline `getstatic` reads ANDed against substituted type-argument stabilities.
- **Kotlin/Native & Kotlin/JS:** No JVM static field semantics; the compiler emits a top-level mangled property with `$stableprop` suffix (e.g., `val androidx_compose_ui_autofill_AutofillManager$stableprop: Int = 0b1`). Mangling is compiler-private — never reference it in user code.
- **Note on `Composer.changed`:** The **compiled call site** performs the `$stable` bitmask resolution; `Composer.changed(Any?)` itself is only an equality probe unaware of `$stable`.

## `stability_config.conf` bitmask syntax (Phase 8)

`*` sets the bit (participates); `_` clears the bit (ignored):

```text
com.example.GenericClass<*,_>   # 0b01 — bit 0 participates, bit 1 ignored
com.example.PairLike<*,*>       # 0b11 — both participate
com.example.PhantomKey<_>       # 0b00 — unconditionally stable
```

## Practical consequences

- Separately compiled all-`val` generics show `runtime stable` — one Int load + bitwise AND at call site, negligible vs an unskipped recomposition.
- `@StabilityInferred(parameters = 0)` → unconditionally stable.
- `@StabilityInferred(parameters = 0b1)` with unstable `T` → unstable at that call site.
- Annotating a class `@Stable`/`@Immutable` hits Phase 6 and skips bitmask/`$stable` emission entirely (developer owns the contract).

## Cross-references

- [twelve-phase-algorithm.md](twelve-phase-algorithm.md) | [understanding-stability-inference](../SKILL.md)
- skydoves/compose-stability-inference: https://github.com/skydoves/compose-stability-inference
