---
name: deferring-state-reads
description: Use this skill to push frequently-changing Jetpack Compose state reads (scroll position, animation values, drag offsets) out of Composition and into Layout or Draw using lambda modifiers (Modifier.offset { }, Modifier.layout { }, Modifier.graphicsLayer { }, Modifier.drawBehind { }, Modifier.drawWithCache { }). Covers the three-phase model (Composition, Layout, Draw), downward invalidation, the modifier-phase cheat sheet, and () -> T lambda providers across composables. Trigger on every-frame work, scroll jank, animation jank, dropped frames, animated alpha/offset, "the whole subtree recomposes on scroll", Modifier.alpha(state.value), Modifier.offset(x.dp), or graphicsLayer.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - recomposition
  - phases
  - lambda-modifiers
  - graphicslayer
  - scroll-perf
  - animation-jank
---

# Deferring State Reads — Move Hot Reads from Composition to Draw

Compose runs **Composition → Layout → Draw** every frame. **A state read at phase N invalidates phase N and every phase below it.** Moving hot reads (animations, scroll, drag) from Composition down to Layout or Draw via lambda modifiers is typically the single largest animation/scroll perf win.

## When to use / When NOT to use

- **Use** when animations, scroll (`scrollState.value`), or drag offsets recompose subtrees every frame (e.g., `Modifier.alpha(progress.value)`, `Modifier.offset(x.dp)`, `Modifier.padding(state.dp)`), or when hot `Float`/`Int` values are passed across composables.
- **Do NOT use** for rare user interactions (clicks, dialogs), when state structurally chooses which composable to emit (show/hide/swap), when an unstable parameter is the actual blocker (check compiler reports + [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)), or when filtering many hot inputs into one rare boolean ([choosing-derivedstateof](../choosing-derivedstateof/SKILL.md)).

## Prerequisites

- Three-phase mechanics, restart scopes, and backwards-write rules: see [references/three-phases.md](references/three-phases.md).
- Lambda modifiers (`offset { }`, `graphicsLayer { }`, `drawBehind { }`, `drawWithCache { }`) exist on all supported Compose versions; Compose UI **1.7+** adds `rememberGraphicsLayer()` and GA `Modifier.animateItem()`.
- Verify counts in Layout Inspector or `@TraceRecomposition` (`compose-stability-analyzer`) and measure final perf on a **release + R8 + real device** build.

## Modifier-phase cheat sheet

| Value form (Composition — highest cost) | Lambda form | Target phase |
| --- | --- | --- |
| `Modifier.offset(x: Dp, y: Dp)` | `Modifier.offset { IntOffset(xPx, yPx) }` | **Layout** (watch: **px**, not `dp`) |
| `Modifier.padding(Dp)` / `padding(PaddingValues)` | `Modifier.layout { measurable, constraints -> ... }` | **Layout** (`padding` has **no** lambda overload) |
| `Modifier.size(Dp)` | `Modifier.layout { ... }` (custom) | **Layout** |
| `Modifier.alpha(Float)` | `Modifier.graphicsLayer { alpha = ... }` | **Draw** |
| `Modifier.rotate(Float)` | `Modifier.graphicsLayer { rotationZ = ... }` | **Draw** |
| `Modifier.scale(Float)` | `Modifier.graphicsLayer { scaleX = ...; scaleY = ... }` | **Draw** |
| `Modifier.background(Color)` | `Modifier.drawBehind { drawRect(color) }` | **Draw** |
| Heavy per-frame `Path`/`Brush` draw | `Modifier.drawWithCache { ...; onDrawBehind { } }` | **Draw** (rebuilds cache only on key/size change) |

## Workflow

1. **Locate hot `.value` / `by state` reads** (`animatedFloat`, `scrollState.value`, drag offsets) inside composable bodies.
2. **Swap value-form modifiers to lambda form** using the table above so reads execute in Layout or Draw without invalidating Composition.
3. **Combine multiple per-frame transforms into one `Modifier.graphicsLayer { ... }`** (`translationX/Y`, `scaleX/Y`, `rotationZ`, `alpha`, `cameraDistance`, `clip`, `shape`).
4. **Pass hot values across composables as lambda providers (`() -> T`)** so callers never read `.value` and receivers defer reads into their own lambda modifiers.
5. **Choose `drawWithCache { }` over `drawBehind { }`** when per-frame drawing reuses rebuildable `Path`/`Brush`/gradient objects.
6. **Verify** in Layout Inspector / `@TraceRecomposition`: parent recomposition count stops climbing per frame; if it still climbs, grep for remaining `.value` or `by state` reads.

## Patterns

### Animated offset & scroll-driven sticky header

```kotlin
// WRONG: reads .value in Composition → recomposes subtree every frame / scroll pixel
Box(Modifier.offset(x = animatedX.value.dp))
Header(Modifier.offset(y = scrollState.value.dp))

// RIGHT: lambda reads in Layout only (note: IntOffset takes pixels; convert dp via .roundToPx() if needed)
Box(Modifier.offset { IntOffset(animatedX.value.toInt(), 0) })
Header(Modifier.offset { IntOffset(0, scrollState.value) })
```

### Animated alpha & combined transforms

```kotlin
// WRONG: Modifier.alpha(Float) reads in Composition every frame
Box(Modifier.alpha(animatedAlpha))

// RIGHT: single Draw-phase graphicsLayer node handles alpha + scale + translation
Box(
    Modifier.graphicsLayer {
        alpha = progress
        scaleX = 1f + 0.2f * progress
        scaleY = 1f + 0.2f * progress
        translationX = progress * 32.dp.toPx()
    }
)
```

### Lambda providers across composables

```kotlin
// WRONG: reading Float in Parent recomposes Parent + siblings every frame
@Composable fun Parent(scrollOffset: Float) = Child(scrollOffset)
@Composable fun Child(scrollOffset: Float) = Box(Modifier.offset { IntOffset(0, scrollOffset.toInt()) })

// RIGHT: stable () -> Float reference defers read into Child's Layout phase
@Composable fun Parent(scrollOffset: () -> Float) = Child(scrollOffset)
@Composable fun Child(scrollOffset: () -> Float) = Box(Modifier.offset { IntOffset(0, scrollOffset().toInt()) })
```

### Per-frame Draw work (`drawBehind` / `drawWithCache`)

```kotlin
// WRONG: Modifier.background(color) reads animatedColor in Composition
Box(Modifier.background(animatedColor.value))

// RIGHT (solid color — Draw phase only)
Box(Modifier.drawBehind { drawRect(animatedColor.value) })

// RIGHT (heavy Brush/Path — cached across frames, only onDrawBehind reruns)
Box(
    Modifier.drawWithCache {
        val brush = Brush.linearGradient(listOf(start, end), Offset.Zero, Offset(size.width, size.height))
        onDrawBehind { drawRect(brush, alpha = animatedAlpha.value) }
    }
)
```

## Mandatory rules & Verification

- **MUST** use lambda modifiers for state changing faster than once per user interaction (never `alpha`/`rotate`/`scale`/`offset(dp)` value forms for hot state; use `graphicsLayer { }` for transforms).
- **MUST NOT** read hot state in a composable body when a lambda modifier can defer it, and **MUST NOT** perform backwards writes (writing to a `MutableState` already read in the same composition pass — see [references/three-phases.md](references/three-phases.md)).
- **PREFERRED:** `() -> T` lambda providers across composable boundaries; `drawWithCache { }` over `drawBehind { }` for rebuildable brushes/paths.
- **Verify:**
  - [ ] Layout Inspector & release + R8 + real-device `@TraceRecomposition(traceStates = true)` show ~0 parent recompositions per frame (only Layout/Draw runs).
  - [ ] Grep confirms no value-form `alpha`/`rotate`/`scale`/`offset(dp)` fed by hot state and cross-composable hot values use `() -> T`.
  - [ ] Visual parity checked in release (no `dp` vs `px` mismatch in `Modifier.offset { IntOffset(...) }`).

## References

- Deep dive: [references/three-phases.md](references/three-phases.md) — downward invalidation, restart scopes, backwards-write rule, full modifier-phase cheat sheet.
- Android Developers — [Phases](https://developer.android.com/develop/ui/compose/phases), [Performance: phases](https://developer.android.com/develop/ui/compose/performance/phases), [Graphics modifiers](https://developer.android.com/develop/ui/compose/graphics/draw/modifiers), [Custom modifiers](https://developer.android.com/develop/ui/compose/custom-modifiers).
- Ben Trengrove — [Debugging recomposition](https://medium.com/androiddevelopers/jetpack-compose-debugging-recomposition-bfcf4a6f8d37); skydoves — [Jetpack Compose Mechanism](https://speakerdeck.com/skydoves/jetpack-compose-mechanism).
