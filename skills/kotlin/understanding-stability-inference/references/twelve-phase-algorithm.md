# Twelve-Phase Stability Inference Algorithm

Pseudocode companion to [understanding-stability-inference](../SKILL.md), mirroring `Stability.kt`, `StabilityInferencer.kt`, and `ClassStabilityTransformer.kt`. First matching phase wins; `visited` tracks active recursion for cycle detection.

## Top-level algorithm

```text
fun stabilityOf(type: KotlinType, visited: Set<ClassId> = emptySet()): Stability {
  // Phase 1 — primitive / String / Unit / function fast path
  if (type.isPrimitiveOrPrimitiveArray || type.isString || type.isUnit ||
      type.isFunctionType || type.isSuspendFunctionType)
    return Stability.Certain(stable = true)

  // Phase 2 — bare type parameter
  if (type is TypeParameter) return Stability.Parameter(type)

  // Phase 3 — nullable unwrap (`Int?` -> `Int`)
  if (type.isMarkedNullable) return stabilityOf(type.makeNotNullable(), visited)

  // Phase 4 — inline / value class -> underlying type
  if (type.isInlineClass) return stabilityOf(type.underlyingType, visited)

  // Phase 5 — cycle detection (conservative bail guarantees termination)
  val classId = type.classId ?: return Stability.Unknown
  if (classId in visited) return Stability.Certain(stable = false)

  // Phase 6 — annotations (`@Stable`, `@Immutable`, `@StableMarker`)
  if (type.hasAnnotation(STABLE_ANNOTATION) ||
      type.hasAnnotation(IMMUTABLE_ANNOTATION) ||
      type.hasMetaAnnotation(STABLE_MARKER_ANNOTATION))
    return Stability.Certain(stable = true)

  // Phase 7 — Known Stable Constructs registry (Pair, Triple, ImmutableList, dagger.Lazy, ...)
  KnownStableConstructs[classId]?.let { bitmask ->
    return Stability.Parameter(type, bitmask)
  }

  // Phase 8 — external config (`stability_config.conf`)
  if (StabilityConfig.matches(classId))
    return Stability.Parameter(type, StabilityConfig.bitmaskFor(classId))

  // Phase 9 — external module (`@StabilityInferred` from separate compilation)
  type.classDescriptor.findAnnotation(STABILITY_INFERRED)?.let { ann ->
    return Stability.Runtime(classId, ann.argumentValue("parameters") as Int)
  }

  // Phase 10 — Java class (no config match -> conservative UNSTABLE)
  if (type.isJavaClass) return Stability.Certain(stable = false)

  // Phase 11 — interface / abstract class -> UNKNOWN (runtime `===`)
  if (type.isInterface || type.isAbstractClass) return Stability.Unknown

  // Phase 12 — field-by-field analysis across linearized hierarchy
  return analyzeFields(type, visited + classId)
}
```

## Phase 12 — field analysis & `Combined.normalize()`

```text
fun analyzeFields(type: KotlinType, visited: Set<ClassId>): Stability {
  if (type.isEnumClass) return Stability.Certain(stable = true)
  val results = mutableListOf<Stability>()
  for (clazz in type.classDescriptor.linearizedHierarchy) { // subclass + inherited fields
    for (property in clazz.declaredProperties) {
      if (property.isVar) return Stability.Certain(stable = false)
      val fs = stabilityOf(property.type, visited)
      if (fs is Stability.Certain && !fs.stable) return Stability.Certain(stable = false)
      results += fs
    }
  }
  return Stability.Combined(results).normalize()
}

fun List<Stability>.normalize(): Stability = when {
  any { it is Certain && !it.stable }      -> Certain(stable = false) // Unstable dominates
  all { it is Certain && it.stable }       -> Certain(stable = true)
  any { it is Unknown }                    -> Unknown                 // Unknown propagates
  any { it is Runtime || it is Parameter } -> Combined(this)          // defer to runtime $stable
  else                                     -> Certain(stable = true)
}
```

## Worked traces

1. **`data class User(val id: Int, val name: String)`** → Phase 12 checks `Int` & `String` (Phase 1) → `Certain(true)` (`stable class User`).
2. **`class Counter(var count: Int)`** → Phase 12 hits `var` → `Certain(false)` (`unstable class Counter`).
3. **`class Box<T>(val value: T)`** → Phase 12 hits `T` (Phase 2) → `Parameter(0b1)`. Cross-module emits `@StabilityInferred(parameters = 0b1)` for Phase 9.
4. **`data class Node(val id: String, val children: ...)`** progression:
   - `List<Node>` → `List` hits Phase 11 (`Unknown`) before recursing → `Unknown`.
   - `ImmutableList<Node>` → Phase 7 (`0b1`) recurses into `Node` (already in `visited`) → Phase 5 returns `Certain(false)` → `Unstable`.
   - `@Immutable` + `ImmutableList<Node>` → Phase 6 returns `Certain(true)` on entry before Phase 12 recurses → `Stable`.
5. **`interface UiState`** → Phase 11 → `Unknown` (runtime `===`).
6. **`class JavaPojo`** → Phase 10 → `Certain(false)`; add to `stability_config.conf` so Phase 8 fires first.

## Why cycle detection is conservative

Fixed-point iteration over cycles is expensive at compile time and brittle across module boundaries. Compose bails conservatively (`Certain(false)`) in Phase 5; the escape hatch is `@Stable`/`@Immutable` on the recursive type (Phase 6 runs before Phase 12 recurses).

## Compiler source pointers (`androidx.compose.compiler.plugins.kotlin.analysis`)

- `Stability.kt` — `Certain`/`Runtime`/`Unknown`/`Parameter`/`Combined` ADT and `normalize()`.
- `KnownStableConstructs.kt` — Phase 7 hard-coded registry and bitmasks.
- `StabilityConfigParser.kt` — Phase 8 `stability_config.conf` parser (`*`, `**`, `<*,_>`).
- `ClassStabilityTransformer.kt` — emits `@StabilityInferred` and `$stable: Int` (JVM) / `$stableprop` (Native/JS).
- `StabilityInferencer.kt` — orchestrates Phases 1–12.

See [bitmask-encoding.md](bitmask-encoding.md) for how call sites read `$stable` and AND bitmasks at runtime.
