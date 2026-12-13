---
name: ordering-modifier-chains
description: Diagnose and fix Jetpack Compose Modifier ordering bugs — wrong paint region for background, wrong click/ripple area for clickable, wrong clipping for clip, wrong measurement for padding/size, and surprising graphicsLayer scope. Covers the wrap-the-next-modifier mental model, canonical reorders (padding vs background, clickable placement, clip before background, graphicsLayer placement), and why hoisting a Modifier chain via remember { Modifier.… } is rarely a real perf win. Use when asked "why does the click area extend past the visible button", "why is my background painted in the wrong place", "does Modifier order matter", "should I cache my Modifier chain", or when reviewing diffs that reorder modifiers.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - modifier-order
  - clickable
  - clip
  - background
  - padding
  - graphics-layer
  - touch-target
---

# Ordering Modifier Chains

Each modifier wraps everything **below** it as nested calls: `Modifier.a().b().c()` means `a(b(c))`. Top is outermost; bottom is closest to content.

## When to use / not use

- **Use** for wrong background paint bounds, click/ripple area mismatch, unclipped corners, unexpected `padding`/`size` measurement, surprising `graphicsLayer` scope, or questions about caching `Modifier` chains via `remember`.
- **Do NOT use** when chain order is right and the bug is a wrong-phase state read (see [deferring-state-reads](../deferring-state-reads/SKILL.md)), missing lazy keys (see [optimizing-lazy-layouts](../optimizing-lazy-layouts/SKILL.md)), or a legacy `Modifier.composed { }` custom modifier (migrate directly to `Modifier.Node`).

## Observable-order modifiers

| Modifier | Position semantics (top-to-bottom) |
|---|---|
| `padding` | Subtracts inset from bounds passed to everything **below** it. |
| `size` | Constrains bounds at its position in the chain. |
| `background` | Paints across the bounds **at its position** in the chain. |
| `clip` | Clips everything **below** it; anything above is unclipped. |
| `clickable` | Hit-tests & ripples across the bounds **at its position** (includes modifiers **below** it; excludes outer modifiers **above** it). |
| `graphicsLayer` | Wraps everything **below** it in a render layer (alpha, transforms, clip). Does **not** transform hit-test geometry. |

## Canonical patterns

### 1. `background` vs `padding`

```kotlin
// WRONG (intent: red card with 8dp internal padding)
Box(Modifier.padding(8.dp).background(Color.Red)) // paints only inside the inset; 8dp margin stays uncolored

// RIGHT — red fills full box; content is inset 8dp
Box(Modifier.background(Color.Red).padding(8.dp)) { /* content */ }
```

Use `padding → background` only when you intentionally want an uncolored outer margin (e.g., an inner badge).

### 2. `clickable` vs `padding` (visual area vs 48dp touch target)

```kotlin
// WRONG (intent: click fires only on visible icon, not in outer padding)
Box(Modifier.clickable { onTap() }.padding(16.dp)) // clickable wraps padding; taps/ripples fire in the 16dp inset

// RIGHT — click fires only on inner visible area
Box(Modifier.padding(16.dp).clickable { onTap() })

// RIGHT — Material 48dp touch target sandwich: outer spacing unclickable, visual padding clickable
Box(
    Modifier
        .padding(8.dp)          // outer spacing (not tappable)
        .clickable { onTap() }  // hit area includes inner padding below
        .padding(16.dp)         // visual padding inside tap target
)
```

### 3. `clip` before `background` (or atomic `background(color, shape)`)

```kotlin
// WRONG — background paints square bounds; clip only affects children below
Box(Modifier.background(Color.Red).clip(RoundedCornerShape(8.dp)))

// RIGHT — clip wraps background
Box(Modifier.clip(RoundedCornerShape(8.dp)).background(Color.Red))

// PREFERRED — single node handles shape clip + fill atomically
Box(Modifier.background(Color.Red, RoundedCornerShape(8.dp)))
```

### 4. `graphicsLayer` scope and hit-test surprise

```kotlin
// WRONG — alpha fades content only; background above stays opaque
Box(Modifier.background(Color.Red).padding(8.dp).graphicsLayer { alpha = 0.5f }) { Text("Card") }

// RIGHT — layer wraps entire visual unit (background + ripple + content)
Box(Modifier.graphicsLayer { alpha = 0.5f }.clickable { onTap() }.background(Color.Red).padding(8.dp)) { Text("Card") }
```

`graphicsLayer` transforms (translation, scale, rotation) do **not** alter `clickable` hit-test geometry — hit-testing stays on laid-out pre-transform bounds. Use `Modifier.pointerInput { }` with explicit hit-testing for transformed hit areas. See [deferring-state-reads](../deferring-state-reads/SKILL.md) for draw-phase reads.

### 5. `size` vs `padding`

```kotlin
Box(Modifier.size(100.dp).padding(8.dp)) // 100dp box, 8dp inner padding -> 84dp content
Box(Modifier.padding(8.dp).size(100.dp)) // 100dp content + 8dp outer margin -> 116dp total
```

### 6. Hoisting `Modifier` chains via `remember`

```kotlin
// Usually unnecessary — Compose already interns structurally-equal Modifier chains
val rowModifier = remember { Modifier.fillMaxWidth().padding(16.dp) }
```

Inline `Modifier.fillMaxWidth().padding(16.dp)` produces an `equals`-compatible chain. Hoisting saves at most one tiny allocation per item per recomposition and rarely moves `FrameTimingMetric` (see [optimizing-lazy-layouts](../optimizing-lazy-layouts/SKILL.md)).

## Rules

- **MUST** read modifier chains top-to-bottom as nested wrappers.
- **MUST** place `padding` before `clickable` for visual-area-only taps, or `clickable` before `padding` (or the `padding → clickable → padding` sandwich) for Material 48dp touch targets.
- **MUST** place `clip` before `background`, or **PREFER** `Modifier.background(color, shape)`.
- **MUST** place `graphicsLayer` near the top of the chain when alpha/transforms must apply to the whole visual unit.
- **MUST NOT** hoist a `Modifier` chain via `remember` "for perf" without proving a regression via `FrameTimingMetric` in a **release + R8 + real device** benchmark (debug builds lie).
- **MUST NOT** introduce `Modifier.composed { }` to work around ordering; implement a `Modifier.Node` directly.

## Verification

- [ ] Background, border, clip corners, and `graphicsLayer` opacity/transforms cover the exact intended bounds.
- [ ] Tap target and ripple match design intent (including 48dp accessibility targets where required).
- [ ] Any hoisted `Modifier` chain is backed by a release + R8 + real-device `FrameTimingMetric` win; otherwise drop `remember`.
- [ ] No `Modifier.composed { }` was added.

## References

- Android Developers — Modifiers: https://developer.android.com/develop/ui/compose/modifiers
- Android Developers — Custom modifiers (`Modifier.Node`): https://developer.android.com/develop/ui/compose/custom-modifiers
- Android Developers — Graphics modifiers: https://developer.android.com/develop/ui/compose/graphics/draw/modifiers
- Android Developers — Phases of Jetpack Compose: https://developer.android.com/develop/ui/compose/phases
