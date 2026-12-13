---
name: avoiding-subcomposition-pitfalls
description: Use this skill when a Compose tree uses SubcomposeLayout, BoxWithConstraints, or Scaffold and shows extra measure passes, slow first frame, or repeated composition during layout. Covers why SubcomposeLayout composes slots during the measure pass, why BoxWithConstraints subcomposes on every new Constraints value, why nesting Scaffold or BoxWithConstraints multiplies cost, replacing unjustified uses with Modifier.layout { } or Modifier.onSizeChanged, and tuning justified SubcomposeLayout with SubcomposeLayoutState slot reuse policy and precompose. Trigger on BoxWithConstraints, SubcomposeLayout, Scaffold, "extra measure pass", "double measurement", "first frame slow", "subcompose", or BoxWithConstraints hurting LazyColumn scroll perf.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - subcomposelayout
  - boxwithconstraints
  - scaffold
  - layout-phase
  - measure-pass
  - subcomposition
---

# Avoiding Subcomposition Pitfalls — Keep Composition Out of Measure

`SubcomposeLayout` runs child composition **during the measure pass**, trading layout cost for measure-time access to constraints. `BoxWithConstraints`, `material3.Scaffold`, `material3.TabRow`, and lazy layouts all build on it — cost stays hidden until it nests or lands in a hot path (such as lazy list items).

## When to use / When NOT to use

- **Use** when `BoxWithConstraints` is used just to read `maxWidth`/`maxHeight` for modifiers/effects, when `BoxWithConstraints` or `Scaffold` is nested, when `BoxWithConstraints` sits inside `LazyColumn`/`LazyRow`/`LazyVerticalGrid` items, when a custom `SubcomposeLayout` only computes placement (never child composition), or when Perfetto/Layout Inspector shows `Compose:applyChanges` scaling with constraint changes (rotation, IME, resize).
- **Watch for fresh lambdas in `measurePolicy`:** allocating a new composable lambda inside `subcompose(slotId) { ... }` on every measurement pays full subcomposition cost. (AndroidX enforces this internally via `ComposableLambdaInMeasurePolicy`; public wrappers like `BoxWithConstraints` and `Scaffold` suppress it only because their public contract requires it.)
- **Do NOT use** to eliminate a justified `SubcomposeLayout` where child composition genuinely depends on a sibling's measured size or parent constraints — keep and tune it instead.
- **Use another skill** if slow `LazyColumn` items are caused by unstable parameters (check compiler reports + [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)), if animated values invalidate Composition ([deferring-state-reads](../deferring-state-reads/SKILL.md)), or if lazy prefetch windows need tuning (`LazyLayoutCacheWindow` / `NestedPrefetchScope`).

## Prerequisites

- Compose three-phase model ([three-phases.md](../deferring-state-reads/references/three-phases.md)).
- Release + R8 build on a real device for final measurement.
- Layout Inspector or Perfetto with `androidx.compose.runtime:runtime-tracing` enabled.
- Current `androidx.compose.ui:ui` / `foundation` exposing `SubcomposeSlotReusePolicy(maxSlotsToRetainForReuse: Int)` and pausable lazy subcomposition.

## Workflow

1. **Find all subcomposers in the hot path:** grep for `BoxWithConstraints`, `Scaffold`, and `SubcomposeLayout` (plus wrappers delegating to them).
2. **Check if constraints drive Composition:** picking between different composable trees (`maxWidth < 600.dp`) justifies `BoxWithConstraints`; reading `maxWidth` only to feed a modifier or calculation does not.
3. **Replace size-only `BoxWithConstraints`:** use `Modifier.onSizeChanged { ... }` or `Modifier.layout { measurable, constraints -> ... }` — both run in Layout with zero subcomposition.
4. **Eliminate nesting:** collapse nested `Scaffold`s into one root `Scaffold` (using its `topBar`, `bottomBar`, `snackbarHost`, `floatingActionButton` slots) and replace inner `BoxWithConstraints` with plain `Box`/`Column`/`Row`.
5. **Hoist out of lazy items:** never wrap `LazyColumn`/`LazyRow`/`LazyVerticalGrid` items in `BoxWithConstraints`. Read constraints once above the lazy layout and pass a plain `Boolean` or width down.
6. **Tune justified `SubcomposeLayout`:** pass `SubcomposeLayoutState(SubcomposeSlotReusePolicy(n))` so disappearing/reappearing slots reuse slot tables instead of recomposing (the default no-op policy disposes eagerly). Hoist `subcompose(slotId) { ... }` lambdas into `remember`-stable references where possible.
7. **Precompose predictable upcoming slots:** call `state.precompose(slotId, content)` on an earlier frame (dispose the returned `PrecomposedSlotHandle` if unused) so the measure-pass `subcompose` skips composition.
8. **Verify in Perfetto + Layout Inspector:** with `runtime-tracing`, confirm `Compose:recompose` and `Compose:applyChanges` fire only on true structural changes (rotation, navigation, inserts), not per constraint tick.

## Patterns

### Size read only → `Modifier.onSizeChanged` (not `BoxWithConstraints`)

```kotlin
// WRONG: subcomposes during measure on every constraint change just to read maxWidth
@Composable
fun ParallaxHeader(scrollOffset: () -> Float) {
    BoxWithConstraints {
        val widthPx = with(LocalDensity.current) { maxWidth.toPx() }
        Image(
            painter = painterResource(R.drawable.hero),
            modifier = Modifier.fillMaxWidth().height(220.dp)
                .graphicsLayer { translationX = scrollOffset() * widthPx * 0.2f },
            contentDescription = null,
        )
    }
}

// RIGHT: onSizeChanged runs in Layout (no subcomposition); graphicsLayer runs in Draw
@Composable
fun ParallaxHeader(scrollOffset: () -> Float) {
    var widthPx by remember { mutableStateOf(0f) }
    Image(
        painter = painterResource(R.drawable.hero),
        modifier = Modifier.fillMaxWidth().height(220.dp)
            .onSizeChanged { widthPx = it.width.toFloat() }
            .graphicsLayer { translationX = scrollOffset() * widthPx * 0.2f },
        contentDescription = null,
    )
}
```

### `BoxWithConstraints` inside lazy items → hoist above the lazy layout

```kotlin
// WRONG: every visible item/cell pays a subcomposition during the lazy layout's measure pass
LazyVerticalGrid(columns = GridCells.Fixed(2)) {
    items(products, key = { it.id }) { product ->
        BoxWithConstraints {
            if (maxWidth < 360.dp) CompactProductCard(product) else WideProductCard(product)
        }
    }
}

// RIGHT: one BoxWithConstraints at the root; items receive a stable, skippable Boolean
BoxWithConstraints {
    val isCompact = maxWidth / 2 < 360.dp
    LazyVerticalGrid(columns = GridCells.Fixed(2)) {
        items(products, key = { it.id }) { product ->
            if (isCompact) CompactProductCard(product) else WideProductCard(product)
        }
    }
}
```
*(Same rule applies to `LazyColumn`/`LazyRow`: hoist `BoxWithConstraints` around the list and pass `isWide: Boolean` to `RowContent(row, isWide)`.)*

### Nested `Scaffold` → collapse to one

```kotlin
// WRONG: nested Scaffolds double measure-phase subcomposition on IME/rotation/inset changes
Scaffold(topBar = { TopBar(...) }) { outer ->
    Scaffold(modifier = Modifier.padding(outer), bottomBar = { ProfileTabBar(...) }) { inner ->
        ProfileContent(modifier = Modifier.padding(inner))
    }
}

// RIGHT: one Scaffold using its built-in chrome slots
Scaffold(topBar = { TopBar(...) }, bottomBar = { ProfileTabBar(...) }) { padding ->
    ProfileContent(modifier = Modifier.padding(padding))
}
```

### Tuning a justified `SubcomposeLayout`

```kotlin
@Composable
fun BadgeRow(badges: List<Badge>) {
    val slotState = remember {
        SubcomposeLayoutState(SubcomposeSlotReusePolicy(maxSlotsToRetainForReuse = 8))
    }
    SubcomposeLayout(state = slotState) { constraints ->
        val placeables = subcompose(slotId = "badges") {
            badges.fastForEach { Badge(it) }
        }.map { it.measure(constraints) }
        layout(placeables.sumOf { it.width }, placeables.maxOf { it.height }) {
            var x = 0
            placeables.fastForEach { p -> p.place(x, 0); x += p.width }
        }
    }
}
```
For predictable upcoming slots, call `slotState.precompose(slotId, content)` on a prior frame and dispose the `PrecomposedSlotHandle` if not needed.

## Mandatory rules & Verification

- **MUST NOT** use `BoxWithConstraints` solely to feed a modifier/Layout/Draw calculation; use `Modifier.onSizeChanged { }` or `Modifier.layout { }`.
- **MUST NOT** place `BoxWithConstraints` inside `LazyColumn`/`LazyRow`/`LazyVerticalGrid` items or nest `Scaffold` inside `Scaffold`.
- **MUST** keep `SubcomposeLayout` when child composition genuinely depends on measured constraints/sibling size, and pass a `SubcomposeSlotReusePolicy` to `SubcomposeLayoutState` whenever slots come and go (or document that all slots are permanent).
- **PREFERRED:** `state.precompose(slotId, content)` for predictable upcoming slots; hoist `subcompose` content lambdas into `remember`-stable references (avoiding `ComposableLambdaInMeasurePolicy` overhead).
- **Verify:**
  - [ ] Perfetto (`runtime-tracing`) shows `Compose:recompose` / `Compose:applyChanges` no longer fire per constraint change; Layout Inspector counts stay flat across non-structural resize ticks.
  - [ ] Grep finds zero `BoxWithConstraints` inside lazy items and zero nested `Scaffold`s.
  - [ ] Retained custom `SubcomposeLayout`s configure `SubcomposeSlotReusePolicy` (or document permanent slots) and avoid unintentional per-measure lambda allocations.

## References

- [three-phases.md](../deferring-state-reads/references/three-phases.md) — three-phase model explaining why composition during measure is costly.
- Android Developers — [Custom layouts](https://developer.android.com/develop/ui/compose/layouts/custom), [Phases](https://developer.android.com/develop/ui/compose/phases), [`SubcomposeLayout`](https://developer.android.com/reference/kotlin/androidx/compose/ui/layout/package-summary#SubcomposeLayout(androidx.compose.ui.Modifier,kotlin.Function2)).
- AOSP source: [SubcomposeLayout.kt](https://cs.android.com/androidx/platform/frameworks/support/+/androidx-main:compose/ui/ui/src/commonMain/kotlin/androidx/compose/ui/layout/SubcomposeLayout.kt), [BoxWithConstraints.kt](https://cs.android.com/androidx/platform/frameworks/support/+/androidx-main:compose/foundation/foundation-layout/src/commonMain/kotlin/androidx/compose/foundation/layout/BoxWithConstraints.kt), [Scaffold.kt](https://cs.android.com/androidx/platform/frameworks/support/+/androidx-main:compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/Scaffold.kt).
- Chris Banes — [Composable metrics](https://chrisbanes.me/posts/composable-metrics/); skydoves — [Jetpack Compose Mechanism](https://speakerdeck.com/skydoves/jetpack-compose-mechanism).
