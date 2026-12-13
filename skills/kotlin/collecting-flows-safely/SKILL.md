---
name: collecting-flows-safely
description: Use this skill to migrate Compose UI from collectAsState() to collectAsStateWithLifecycle(), hoist Flow<T> parameters out of composables, and apply .conflate() / .distinctUntilChanged() / snapshotFlow to stop background CPU/battery drain and chatty-flow invalidations. Covers ViewModel StateFlow/SharedFlow consumers, sensor/location/websocket streams, Lifecycle.State.STARTED vs RESUMED, and the Flow-as-parameter antipattern. Trigger on collectAsState, collectAsStateWithLifecycle, lifecycle-aware flow collection, Lifecycle.State.STARTED, background battery drain, snapshotFlow, Flow parameter on a composable, conflate, or distinctUntilChanged.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - collectasstatewithlifecycle
  - flow
  - lifecycle
  - battery
  - snapshotflow
  - side-effects
---

# Collecting Flows Safely — Tie Upstream Work to the UI Lifecycle

`collectAsState()` keeps collecting while the app is backgrounded, wasting CPU and battery. `collectAsStateWithLifecycle()` ties collection to a `Lifecycle.State` (default `STARTED`) so backgrounding pauses upstream work. Pair high-frequency flows with `.conflate()` and `.distinctUntilChanged()`. Never pass `Flow<T>` as a composable parameter — `Flow` is unstable and blocks skipping for the entire composable.

## When to use / When NOT to use

- **Use** for ViewModel/Repository `StateFlow`, `SharedFlow`, or cold `Flow` consumers; sensor, GPS, location, or websocket streams; background battery drain / wakelock noise; `fun Screen(state: Flow<State>)` signatures; `STARTED` vs `RESUMED` questions; or State → Flow bridges via `snapshotFlow`.
- **Do NOT use** for composition-internal state (prefer `mutableStateOf`; see [using-efficient-effects](../using-efficient-effects/SKILL.md)), for existing `State<T>` (never wrap `State` into a `Flow` just to call `collectAsStateWithLifecycle()`), or for truly always-on work while `STOPPED` (move to `Service`, `WorkManager`, or Activity `repeatOnLifecycle`).

## Prerequisites

- Compose UI 1.4+ and `androidx.lifecycle:lifecycle-runtime-compose` 2.6+.
- For high-frequency values driving animations, consider [deferring-state-reads](../deferring-state-reads/SKILL.md) before `.conflate()`.

## Workflow

1. **Migrate `collectAsState(` → `collectAsStateWithLifecycle()`** for external flows (provide `initialValue` for cold `Flow`/`SharedFlow`; `StateFlow` reads `.value`).
2. **Keep default `minActiveState = Lifecycle.State.STARTED`** (matches `repeatOnLifecycle`); use `RESUMED` only for focus-required foreground HUDs (document why); **never** use `CREATED`.
3. **Throttle chatty flows (>1 emission / ~100 ms):** wrap `.conflate().distinctUntilChanged()` in `remember(key)` upstream (requires accurate `equals()`).
4. **Hoist `Flow<T>` params out of composables:** collect at caller and pass `T` (or `() -> T` for very hot producers).
5. **Bridge State → Flow** via `LaunchedEffect` + `snapshotFlow { ... }.distinctUntilChanged()` for analytics/side effects without recomposing.
6. **Verify:** background app to confirm upstream logs/sensors pause within one frame; check `@TraceRecomposition(traceStates = true)` shows one recomposition per meaningful emission.

## Patterns

### Lifecycle-aware collection (+ `RESUMED` option)

```kotlin
// WRONG: keeps collecting and running upstream work while backgrounded
val state by viewModel.uiState.collectAsState()

// RIGHT: pauses upstream collection when STOPPED (default minActiveState = STARTED)
val state by viewModel.uiState.collectAsStateWithLifecycle()

// RIGHT (focus-required foreground widget only — document rationale)
val hud by viewModel.hudState.collectAsStateWithLifecycle(minActiveState = Lifecycle.State.RESUMED)
```

### Never pass `Flow<T>` as a composable parameter

```kotlin
// WRONG: Flow is unstable (blocks skipping) and collection lifecycle is unclear
@Composable
fun PriceTicker(prices: Flow<Price>) {
    val price by prices.collectAsState(initial = Price.ZERO)
    Text(price.formatted)
}

// RIGHT: collect at caller, pass stable value
@Composable fun PriceTicker(price: Price) = Text(price.formatted)

@Composable
fun TickerScreen(viewModel: TickerViewModel) {
    val price by viewModel.price.collectAsStateWithLifecycle()
    PriceTicker(price)
}
```

### High-frequency flows → `remember` + `.conflate().distinctUntilChanged()`

```kotlin
// WRONG: hundreds of emissions/sec invalidate UI per emission
val tilt by repository.tilt.collectAsStateWithLifecycle(initialValue = 0f)

// RIGHT: remember the operator chain; keep only latest changed value
val flow = remember(repository) { repository.tilt.conflate().distinctUntilChanged() }
val tilt by flow.collectAsStateWithLifecycle(initialValue = 0f)
```

### State → Flow for fire-and-forget reactions (`snapshotFlow`)

```kotlin
// LESS PREFERRED: allocates derived state slot in composition just to trigger an effect
val isAtTop by remember { derivedStateOf { listState.firstVisibleItemIndex == 0 } }
LaunchedEffect(isAtTop) { if (isAtTop) reportTop() }

// PREFERRED: reads snapshot state inside coroutine; zero composition invalidation
LaunchedEffect(listState) {
    snapshotFlow { listState.firstVisibleItemIndex == 0 }
        .distinctUntilChanged()
        .filter { it }
        .collect { reportTop() }
}
```

## Mandatory rules & Verification

- **MUST** use `collectAsStateWithLifecycle()` for external flows and **MUST NOT** pass `Lifecycle.State.CREATED` or rewrap `State<T>` into a `Flow`.
- **MUST NOT** declare `Flow<T>` composable parameters; collect at the caller and pass `T` (or `() -> T`).
- **MUST** wrap `.conflate()` / `.distinctUntilChanged()` in `remember(key)` for flows emitting faster than ~100 ms (with valid `equals()`).
- **PREFERRED:** `snapshotFlow { ... }` over `derivedStateOf` for fire-and-forget side effects.
- **Verify:**
  - [ ] `grep -R "collectAsState(" src/` has 0 external-flow hits; `grep -R ": Flow<" src/` has 0 composable params.
  - [ ] Backgrounding pauses upstream logs/sensors within one frame (and Energy Profiler / Battery Historian shows no backgrounded screen work).
  - [ ] `@TraceRecomposition(traceStates = true)` shows one recomposition per meaningful emission; any `RESUMED` usage is documented.

## References

- Sibling skills: [using-efficient-effects](../using-efficient-effects/SKILL.md), [deferring-state-reads](../deferring-state-reads/SKILL.md).
- Manuel Vivo — [Consuming flows safely in Jetpack Compose](https://medium.com/androiddevelopers/consuming-flows-safely-in-jetpack-compose-cde014d0d5a3).
- Android Developers — [Lifecycle-aware coroutines](https://developer.android.com/topic/libraries/architecture/coroutines), [`lifecycle-runtime-compose` releases](https://developer.android.com/jetpack/androidx/releases/lifecycle), [Compose side effects](https://developer.android.com/develop/ui/compose/side-effects).
- skydoves — [6 Jetpack Compose Guidelines](https://medium.com/proandroiddev/6-jetpack-compose-guidelines-to-optimize-your-app-performance-be18533721f9).
