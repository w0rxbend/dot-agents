# Three Phases — Composition, Layout, Draw

Companion mechanics reference for [SKILL.md](../SKILL.md).

## 1. Three phases & downward invalidation

Every Compose frame executes **Composition → Layout → Draw**, each with its own change-tracking pipeline so unchanged phases are skipped:

1. **Composition:** runs `@Composable` functions, opens restart scopes recording `State` reads, builds/diffs LayoutNodes + modifiers.
2. **Layout:** calls `measure(constraints)` and `placeRelative(x, y)`. Lambda layout modifiers (`offset { }`, `layout { }`) read here. *(Note: `Modifier.padding` has **no** lambda overload — use `Modifier.layout { }` for animated insets.)*
3. **Draw:** records canvas draw commands (`graphicsLayer { }`, `drawBehind { }`, `drawWithCache { }`).

> **Rule:** A state read at phase N invalidates phase N and every phase below it.

| Read phase | Invalidates Composition | Invalidates Layout | Invalidates Draw |
| --- | --- | --- | --- |
| Composition (body / value modifier) | YES | YES | YES |
| Layout (lambda layout modifier) | NO | YES | YES |
| Draw (lambda draw modifier) | NO | NO | YES |

## 2. Restart scopes, observers, and phase flags

- **Restart scopes:** each `restartable` composable subscribes to snapshot reads in its body. Inline composables (`Row`, `Column`, `Box`, `Layout`) have **no** restart scope — reads inside them attach to the nearest enclosing restartable composable.
- **Active snapshot observer:** `State<T>.value` registers with whichever observer is active on the stack — restart scope (Composition), layout invalidation list (`offset { }`), or draw invalidation list (`graphicsLayer { }`, `drawBehind { }`).
- **Per-LayoutNode flags:** `needsRemeasure` (size/constraints changed), `needsRelayout` (placement only, e.g. `offset { }` — no remeasure), `needsRedraw` (draw only, e.g. `graphicsLayer { }`).

## 3. The backwards-write rule

Never write to a `MutableState` already read in the same composition pass — the runtime aborts recomposition and marks the scope dirty (risking infinite aborted loops):

```kotlin
@Composable
fun BadCounter() {
    var count by remember { mutableStateOf(0) }
    if (count == 0) count = 1 // WRONG: backwards write in same composition pass
    Text("$count")
}
```

Perform writes in `LaunchedEffect`, `SideEffect`, event callbacks, or derived computations — and never mutate state inside `Modifier.layout { }` (surface side effects via callbacks or `LayoutModifierNode`).

## 4. Comprehensive modifier-phase cheat sheet

| Layout-affecting modifier | Read phase | Draw-affecting modifier | Read phase |
| --- | --- | --- | --- |
| `size(Dp)` / `widthIn` / `heightIn` | Composition | `alpha(Float)` / `rotate(Float)` / `scale(Float)` | Composition |
| `padding(Dp)` / `padding(PaddingValues)` | Composition (no lambda form) | `graphicsLayer(...)` value form | Composition |
| `offset(Dp, Dp)` / `absoluteOffset(Dp, Dp)` | Composition | `graphicsLayer { ... }` lambda form | **Draw** |
| `offset { IntOffset }` / `absoluteOffset { }` | **Layout** | `background(Color, Shape)` / `background(Brush, Shape, Float)` | Composition |
| `layout { measurable, constraints -> }` | **Layout** (animated inset escape hatch) | `drawBehind { ... }` / `drawWithContent { ... }` | **Draw** |
| `onSizeChanged { }` / `onGloballyPositioned { }` | **Layout** (after measure / place) | `drawWithCache { ... }` | **Draw** (rebuilds on key change) |
| `aspectRatio` / `fillMaxWidth` / `weight` | Composition | `clip(Shape)` / `shadow(elevation, shape)` | Composition |

**Notes:**
- `background(Brush, Shape, Float)` reads alpha in Composition; use `drawBehind { drawRect(brush, alpha = a.value) }` or `graphicsLayer { }` for animated alpha.
- `rememberGraphicsLayer()` (Compose UI 1.7+) records a layer once for replay across draws (shared elements, capture effects).
- `Modifier.composed { }` is **discouraged** (not `@Deprecated`, but creates a fresh composable scope per call site, defeating skipping); author custom modifiers with `Modifier.Node`.

## 5. Quick decision tree

1. Hot state only sets a `dp`/`Float`/`Color` on a modifier → switch to lambda modifier.
2. `alpha`/`scale`/`rotate`/`translation` → `Modifier.graphicsLayer { ... }`.
3. Position only (no size change) → `Modifier.offset { IntOffset(...) }`.
4. Custom drawing → `Modifier.drawBehind { }` (simple) or `Modifier.drawWithCache { }` (rebuildable resources).
5. Decides which composable to emit (show/hide/swap) → lambda modifiers cannot help; check compiler reports and [stabilizing-compose-types](../../stabilizing-compose-types/SKILL.md).
6. Hot `Float`/`Int`/`Dp` crosses composable boundaries → pass `() -> T` and read inside a lambda modifier at the leaf.

## 6. References

- Android Developers — [Phases](https://developer.android.com/develop/ui/compose/phases), [Performance: phases](https://developer.android.com/develop/ui/compose/performance/phases), [Graphics modifiers](https://developer.android.com/develop/ui/compose/graphics/draw/modifiers).
- Ben Trengrove — [Debugging recomposition](https://medium.com/androiddevelopers/jetpack-compose-debugging-recomposition-bfcf4a6f8d37); Chris Banes — [Composable Metrics](https://chrisbanes.me/posts/composable-metrics/); skydoves — [Jetpack Compose Mechanism](https://speakerdeck.com/skydoves/jetpack-compose-mechanism).
