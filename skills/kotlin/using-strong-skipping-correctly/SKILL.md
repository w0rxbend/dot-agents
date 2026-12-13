---
name: using-strong-skipping-correctly
description: Reason about Jetpack Compose Strong Skipping Mode (default since Kotlin 2.0.20) — skippability of unstable params via ===, auto-remembering of capturing lambdas in @Composable scopes, non-@Composable memoization gaps (LazyListScope.items, Modifier.pointerInput, object expressions), why @Stable/@Immutable still matter, and escape hatches (@DontMemoize, @NonSkippableComposable, @NonRestartableComposable, @ReadOnlyComposable). Use when asked "do I still need @Stable?", "does this composable skip?", "why does this still recompose despite strong skipping", "when do I need @DontMemoize or @NonSkippableComposable?", or when migrating from older Compose.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - strong-skipping
  - recomposition
  - lambda-memoization
  - dont-memoize
  - non-skippable-composable
  - kotlin-2.0.20
  - compose-compiler
---

# Using Strong Skipping Correctly

**Strong Skipping Mode** is **default ON since Kotlin 2.0.20** (`org.jetbrains.kotlin.plugin.compose`). It changes two things:
1. Every restartable composable becomes **skippable** — stable params compare with `equals()`, unstable params compare with `===` (reference equality).
2. Every **capturing** lambda inside a `@Composable` scope is auto-wrapped in `remember(captures) { ... }`. Capture-less lambdas are already compiler singletons and are **not** wrapped.

**Key mental model:** Skippability is a diagnostic, not a KPI. Under strong skipping, nearly every composable prints `restartable skippable` — the real question is *"do its params actually compare equal across the recomposition that matters?"*.

## When to use / not use

- **Use** to verify strong skipping is active, explain why a composable still recomposes despite strong skipping, audit lambda allocations across `@Composable` vs non-`@Composable` scopes, migrate from Kotlin 1.9.x/Compose 1.5.x, or choose escape-hatch annotations.
- **Do NOT use** to explain why a type is classified stable/unstable (see [understanding-stability-inference](../understanding-stability-inference/SKILL.md)) or to fix unstable domain/collection types (see [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)).

## Workflow

### 1. Verify strong skipping is active (in release mode)

Confirm Kotlin **2.0.20+** Compose compiler plugin and inspect **release** reports (debug builds add Live Literals that distort skipping):

```bash
./gradlew :app:dependencies --configuration kotlinCompilerPluginClasspathRelease | grep -i compose
./gradlew :app:assembleRelease
grep -A1 "restartable" app/build/compose_compiler/app-release-composables.txt | head -40
```

- Every restartable composable (even with `List<Foo>` params) should print `restartable skippable`. If `skippable` is missing, either `@NonSkippableComposable` is applied or strong skipping was disabled.
- **Disabling on Kotlin 2.0.20+:** `composeCompiler { featureFlags.add(ComposeFeatureFlag.StrongSkipping.disabled()) }`.
- **Legacy note:** `enableStrongSkippingMode = true` is `@Deprecated("Use the featureFlags option instead")` and only needed on Kotlin 1.9.x / 2.0.0–2.0.10.

### 2. Audit captures & unstable literals inside `@Composable` scopes

- Capture-less lambdas → single shared compiler singleton.
- Lambdas capturing only stable values → auto-remembered via `remember(captures)` and reused while captures compare equal.
- Lambdas/calls passing freshly allocated unstable values (`listOf(...)`, `mapOf(...)`, `copy()` on unstable types) → **fail `===` every recompose** and force recomposition anyway.

```kotlin
// WRONG — fresh List allocates every recompose; unstable param fails === every time
@Composable fun Toolbar(title: String) {
    ActionRow(actions = listOf(Action.Share, Action.Save))
}

// RIGHT — hoist to top-level persistentListOf (or remember { listOf(...) })
private val ToolbarActions = persistentListOf(Action.Share, Action.Save)
@Composable fun Toolbar(title: String) { ActionRow(actions = ToolbarActions) }
```

### 3. Fix non-`@Composable` memoization gaps

Auto-`remember` **only** runs inside `@Composable` scopes. These scopes are **not** `@Composable` and allocate fresh lambdas/objects per run unless hoisted manually:
- `LazyListScope.items { }`, `LazyGridScope.items { }`, `LazyVerticalGrid.items { }`
- `Modifier.pointerInput { }`, `Modifier.draggable { }`, `Modifier.scrollable { }`
- `Modifier.drawBehind { }`, `Modifier.drawWithCache { }`
- Object expressions & SAM conversions (`object : DefaultLifecycleObserver { }`)
- Coroutine builders inside non-`@Composable` scopes

```kotlin
// WRONG — items { } is LazyListScope (not @Composable); onClick allocates every recompose and fails ===
LazyColumn {
    items(snacks, key = { it.id }) { snack ->
        SnackRow(snack, onClick = { vm.select(snack.id) })
    }
}

// RIGHT — remember keyed on stable id, or best: pass method reference directly
LazyColumn {
    items(snacks, key = { it.id }) { snack ->
        val onClick = remember(snack.id) { { vm.select(snack.id) } }
        SnackRow(snack, onClick = onClick) // or SnackRow(snack, onClick = vm::select)
    }
}
```

### 4. Keep `@Immutable` / `@Stable` on hot data types

Strong skipping uses `===` for unstable params. Any `copy()`, `map { }`, or builder producing a structurally-equal new instance fails `===` and recomposes unless the type is stable (see [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)).

```kotlin
// WRONG — unstable List<String>; Filter.copy() with identical content fails === and recomposes FilterBar
data class Filter(val tags: List<String>, val sort: SortOrder)

// RIGHT — stable; strong skipping compares with equals() so structurally-equal copies skip
@Immutable data class Filter(val tags: ImmutableList<String>, val sort: SortOrder)
```

### 5. Choose escape hatches sparingly

Full signatures, edge cases, and decision matrix live in [escape-hatches.md](references/escape-hatches.md):
- **`@DontMemoize`** (`@Target(EXPRESSION)` **only** — never on a type): opt a specific lambda **literal** out of auto-`remember` when fresh per-call state capture is required (`content(@DontMemoize { ... })`). Rare; measure first.
- **`@NonSkippableComposable`**: opt a function out of skipping (e.g., side-effect-only telemetry/debug composables). Never use to mask misplaced state reads or broken stability.
- **`@NonRestartableComposable`**: drop restart scope on trivial internal pass-throughs; almost never right in app code.
- **`@ReadOnlyComposable`**: pure getters reading `CompositionLocal`s without emitting nodes (e.g., `MaterialTheme.colorScheme`).

```kotlin
// RIGHT — side-effect-only logger that must tick on every recomposition
@NonSkippableComposable
@Composable fun FrameTicker(onTick: () -> Unit) { SideEffect { onTick() } }

// RIGHT — @DontMemoize on lambda expression (NOT parameter type) for intentionally fresh capture
@Composable fun TraceClicks(counter: Int, content: @Composable (() -> Unit) -> Unit) {
    content(@DontMemoize { Log.d("Click", "counter = $counter") })
}
```

### 6. Prove skipping at runtime & guard in CI

Reports only prove skippability at the function boundary. Confirm actual runtime skipping with `@TraceRecomposition(traceStates = true)` from `compose-stability-analyzer` (logcat prints changed params per recomposition), and track compiler report baselines in CI (`./gradlew :app:stabilityCheck`) to catch accidental `skippable` → non-skippable regressions.

## Rules

- **MUST** verify Kotlin 2.0.20+ (and no `StrongSkipping.disabled()` flag) and check release `*-composables.txt` before claiming a composable skips.
- **MUST** confirm whether a lambda sits inside a `@Composable` scope before answering if it is auto-memoized.
- **MUST** prefer `@Immutable`/`@Stable` + `ImmutableList` over relying on `===` in hot paths, and hoist unstable literals (`remember` / `persistentListOf`).
- **MUST NOT** add `@DontMemoize` or `@NonSkippableComposable` without a co-located comment explaining why.

## Verification

- [ ] Kotlin 2.0.20+ confirmed (no `StrongSkipping.disabled()`), or legacy `enableStrongSkippingMode = true` on older Kotlin.
- [ ] Release `*-composables.txt` shows `restartable skippable` on target composables.
- [ ] Audited call sites for unstable literals (`listOf`/`mapOf`) and non-`@Composable` lambdas (`LazyListScope.items`, `pointerInput`, etc.).
- [ ] Every escape-hatch annotation has an inline rationale comment.
- [ ] `@TraceRecomposition` confirms skipping at runtime; CI stability baseline guards regressions.

## References

- [escape-hatches.md](references/escape-hatches.md) — full reference for `@NonRestartableComposable`, `@NonSkippableComposable`, `@DontMemoize`, `@ReadOnlyComposable`.
- Android Developers — Strong Skipping: https://developer.android.com/develop/ui/compose/performance/stability/strongskipping
- Ben Trengrove — Strong Skipping Mode explained: https://medium.com/androiddevelopers/jetpack-compose-strong-skipping-mode-explained-cbdb2aa4b900
- skydoves/compose-stability-analyzer: https://github.com/skydoves/compose-stability-analyzer
