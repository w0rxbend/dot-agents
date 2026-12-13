---
name: choosing-derivedstateof
description: Use this skill to decide when Jetpack Compose derivedStateOf helps and when it is pure overhead. Covers the "input frequency must exceed output frequency" rule, mandatory remember { derivedStateOf { } } wrapping, the stale capture-by-initial-value pitfall for non-state variables (and the remember(key) fix), and snapshotFlow for fire-and-forget side effects. Trigger on derivedStateOf, scroll-position booleans, threshold checks, firstVisibleItemIndex, "show FAB on scroll", recomposition counts not dropping after derivedStateOf, or computed string concatenation.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - recomposition
  - derivedstateof
  - snapshotflow
  - lazylist
  - scroll-perf
  - state
---

# Choosing `derivedStateOf` — Filter Hot Inputs into Cold Outputs

`derivedStateOf` returns a `State` that only invalidates readers when the **derived result** changes, even when input states change far more frequently. Use it **only when input frequency >> output frequency**; otherwise it adds an extra snapshot subscription with zero filtering benefit.

## When to use / When NOT to use

- **Use** when high-frequency inputs (`firstVisibleItemIndex`, `scrollState.value`, drag deltas, animation progress, cart totals) drive a low-frequency output (boolean threshold like "show FAB on scroll", bucketed enum), when debugging a `derivedStateOf` that never updates or fails to reduce recompositions, or when choosing between `derivedStateOf` and `snapshotFlow` for side effects.
- **Do NOT use** when input frequency ≈ output frequency (e.g., `"$first $last"` — use a direct read or `remember(first, last)`), for wrong-phase modifier reads like `Modifier.alpha(state.value)` (fix with [deferring-state-reads](../deferring-state-reads/SKILL.md) first), or to fix unstable parameters (diagnose via compiler reports + [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)).

## Prerequisites

- Compose runtime ≥ 1.0; snapshot-read / restart-scope fundamentals.
- Layout Inspector or `@TraceRecomposition` (`compose-stability-analyzer`) to verify recomposition counts before and after.

## Workflow

1. **Compare frequencies:** input >> output (e.g., `firstVisibleItemIndex` → boolean) → `derivedStateOf`; input ≈ output → direct read (or `remember(a, b)` for expensive pure work).
2. **Wrap in `remember { derivedStateOf { ... } }`** — bare `derivedStateOf` recreates every composition and filters nothing.
3. **Key `remember(...)` on all captured non-`State` vars** (params, locals, props) or they freeze at first-composition values.
4. **Use `LaunchedEffect` + `snapshotFlow`** for one-shot side effects (analytics, logging, snackbar) to avoid subscribing the restart scope.
5. **Verify counts:** recomposition increments only when the derived value flips; if not, check for missing `remember`, sibling reads, or wrong-phase modifiers ([deferring-state-reads](../deferring-state-reads/SKILL.md)).

## Patterns

### Scroll-to-top FAB & bucketing (input >> output)

```kotlin
// WRONG: recomposes on every scrolled item, not just when the boolean flips
val showFab = listState.firstVisibleItemIndex > 0

// RIGHT: invalidates only when crossing index 0
val showFab by remember { derivedStateOf { listState.firstVisibleItemIndex > 0 } }

// RIGHT (bucketing): cartTotal ticks frequently; priceBucket flips at most twice
val priceBucket by remember {
    derivedStateOf {
        when {
            cartTotal.value < 10_000 -> Bucket.Small
            cartTotal.value < 50_000 -> Bucket.Medium
            else -> Bucket.Large
        }
    }
}
```

### Pure overhead (input ≈ output)

```kotlin
// WRONG: first/last change at the same rate as fullName — extra subscription for nothing
val fullName by remember { derivedStateOf { "$first $last" } }

// RIGHT: direct read (or remember(first, last) { computeFullName(first, last) } if expensive)
val fullName = "$first $last"
```

### Captured non-`State` variable (the silent stale-value bug)

```kotlin
// WRONG: threshold freezes at its first-composition value forever
@Composable
fun Header(threshold: Int, listState: LazyListState) {
    val isLarge by remember { derivedStateOf { listState.firstVisibleItemIndex > threshold } }
}

// RIGHT: key remember on every captured non-State variable
@Composable
fun Header(threshold: Int, listState: LazyListState) {
    val isLarge by remember(threshold) {
        derivedStateOf { listState.firstVisibleItemIndex > threshold }
    }
}
```

### One-shot side effect → `snapshotFlow`

```kotlin
// WRONG: runs during composition, can fire repeatedly for the same flip
val pastFold by remember { derivedStateOf { listState.firstVisibleItemIndex > 5 } }
if (pastFold) onScrolledPastFold()

// RIGHT: coroutine-driven, zero restart-scope subscription
LaunchedEffect(listState) {
    snapshotFlow { listState.firstVisibleItemIndex > 5 }
        .distinctUntilChanged()
        .filter { it }
        .collect { onScrolledPastFold() }
}
```

## Mandatory rules & Verification

- **MUST** wrap every `derivedStateOf` in `remember { ... }` and pass all captured non-`State` variables as `remember` keys.
- **MUST NOT** use `derivedStateOf` when input and output frequencies match, or wrap `collectAsState()` / `collectAsStateWithLifecycle()` "just to be safe" (filter upstream with `.distinctUntilChanged()` / `.map { }` on the `Flow`).
- **PREFERRED:** `snapshotFlow { ... }` inside `LaunchedEffect` for fire-and-forget side effects; measure recomposition counts before and after (if unchanged, check [deferring-state-reads](../deferring-state-reads/SKILL.md)).
- **Verify:**
  - [ ] Layout Inspector / `@TraceRecomposition` shows recomposition only when the derived value changes.
  - [ ] Every `derivedStateOf` is inside `remember(...)` keyed on all captured non-`State` variables, with zero input ≈ output uses.
  - [ ] Side effects on derived values use `LaunchedEffect { snapshotFlow { ... }.collect { } }`, not composable-body conditionals.

## References

- Android Developers — [Side-effects: derivedStateOf](https://developer.android.com/develop/ui/compose/side-effects#derivedstateof), [Phases](https://developer.android.com/develop/ui/compose/phases).
- Ben Trengrove — [When should I use derivedStateOf?](https://medium.com/androiddevelopers/jetpack-compose-when-should-i-use-derivedstateof-63ce7954c11b), [Debugging recomposition](https://medium.com/androiddevelopers/jetpack-compose-debugging-recomposition-bfcf4a6f8d37).
- Zach Klipp — [How derivedStateOf works](https://blog.zachklipp.com/how-derivedstateof-works-a-deep-d-er-ive/); skydoves — [6 Jetpack Compose Guidelines](https://medium.com/proandroiddev/6-jetpack-compose-guidelines-to-optimize-your-app-performance-be18533721f9).
