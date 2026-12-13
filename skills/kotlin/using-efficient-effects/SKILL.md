---
name: using-efficient-effects
description: Choose the cheapest correct effect API in Jetpack Compose — LaunchedEffect, DisposableEffect, SideEffect, rememberUpdatedState, and skydoves/compose-effects' RememberedEffect and ViewModelStoreScope. Covers stale-callback bugs in long-lived LaunchedEffect, setup/teardown for non-coroutine subscribers, avoiding a coroutine scope for synchronous key reactions, and per-row ViewModels in LazyColumn. Use when the user mentions LaunchedEffect, DisposableEffect, RememberedEffect, SideEffect, rememberUpdatedState, ViewModelStoreScope, unexpected effect restarts, leaked listeners, or per-item ViewModels.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - launchedeffect
  - disposableeffect
  - rememberedeffect
  - rememberupdatedstate
  - viewmodelstorescope
  - side-effects
---

# Using Efficient Effects

Pick the cheapest effect API matching the lifecycle requirement — wrong choices waste coroutine scopes, leak listeners, or capture stale callbacks.

## When to use / not use

- **Use** when choosing an effect API, fixing stale callbacks or unexpected restarts, managing non-coroutine subscribers, reacting synchronously to key changes, or scoping per-row ViewModels in a `LazyColumn`.
- **Do NOT use** for `State`→`State` derivation (use `derivedStateOf` — see [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md)) or collecting external `Flow`s (use `collectAsStateWithLifecycle()` — see [collecting-flows-safely](../collecting-flows-safely/SKILL.md)).

## Prerequisites

- Compose UI **1.4+** (effects run after composition commits).
- `RememberedEffect`: `com.github.skydoves:compose-effects`.
- `ViewModelStoreScope`: `com.github.skydoves:compose-effects-viewmodel` (`com.skydoves.compose.effects.viewmodel.ViewModelStoreScope`) + `androidx.hilt:hilt-navigation-compose` when using `hiltViewModel()`.

## Decision table

| Need | API | Notes |
|---|---|---|
| Suspending work (network, animation, delay) | `LaunchedEffect(keys...)` | Cancels & relaunches when any key changes. |
| Non-coroutine setup + teardown (listeners, observers, receivers, GL) | `DisposableEffect(keys...) { onDispose { } }` | `onDispose` runs on key change AND composition exit. |
| Synchronous reaction to key change (no coroutine, no teardown) | `RememberedEffect(keys...)` | From `compose-effects`; avoids allocating a coroutine scope. Pair with `DisposableEffect` if cleanup is needed. |
| Fresh callback inside a long-lived `LaunchedEffect` | `rememberUpdatedState(callback)` | Updates ref each recomposition without restarting the coroutine. |
| Per-row `ViewModel` in `LazyColumn`/`LazyRow` | `ViewModelStoreScope(key = stableId)` | Gives each key its own `ViewModelStore`; `onCleared` fires on exit. |
| Publish Compose state to non-Compose object on every commit | `SideEffect { }` | Rare; runs on **every** successful commit — no allocations. |
| One-shot sync computation surviving recomposition | `remember { }` | Runs once per slot; unlike `LaunchedEffect(Unit)` without coroutine overhead. |

## Patterns

### 1. Stale callback in long-lived `LaunchedEffect`

```kotlin
// WRONG — captures initial onTick forever; updated parent lambdas are silently ignored
@Composable fun Timer(onTick: () -> Unit) {
    LaunchedEffect(Unit) { while (true) { delay(1_000); onTick() } }
}

// RIGHT — rememberUpdatedState keeps latest lambda without restarting the coroutine
@Composable fun Timer(onTick: () -> Unit) {
    val latest by rememberUpdatedState(onTick)
    LaunchedEffect(Unit) { while (true) { delay(1_000); latest() } }
}
```

### 2. Non-coroutine subscriber: `DisposableEffect` over `LaunchedEffect` + `awaitCancellation`

```kotlin
// WRONG — wastes a coroutine scope and obscures teardown
LaunchedEffect(client) {
    val listener = LocationListener { /* ... */ }
    try { client.register(listener); awaitCancellation() } finally { client.unregister(listener) }
}

// RIGHT — explicit setup/teardown on key change and composition exit
DisposableEffect(client) {
    val listener = LocationListener { /* ... */ }
    client.register(listener)
    onDispose { client.unregister(listener) }
}
```

### 3. Synchronous key reaction: `RememberedEffect` over `LaunchedEffect`

```kotlin
// WRONG — allocates/cancels a coroutine scope for synchronous work
LaunchedEffect(themeKey) { applyTheme(themeKey) }

// RIGHT (com.github.skydoves:compose-effects)
import com.skydoves.compose.effects.RememberedEffect
RememberedEffect(themeKey) { applyTheme(themeKey) }
```

### 4. Per-row ViewModels in `LazyColumn`

```kotlin
// WRONG — hiltViewModel() resolves to parent NavBackStackEntry; every row shares ONE VM
LazyColumn {
    items(rows, key = { it.id }) { row ->
        val vm = hiltViewModel<RowVm>()
        RowContent(row, vm)
    }
}

// RIGHT — scoped ViewModelStore per stable row id; onCleared runs when row leaves
import com.skydoves.compose.effects.viewmodel.ViewModelStoreScope
LazyColumn {
    items(rows, key = { it.id }) { row ->
        ViewModelStoreScope(key = row.id) {
            val vm = hiltViewModel<RowVm>()
            RowContent(row, vm)
        }
    }
}
```

### 5. One-shot per-slot work: `remember { }` over `LaunchedEffect(Unit)`

```kotlin
// WRONG — allocates a coroutine and re-runs on re-attachment after configuration change
@Composable fun Greeter(name: String) {
    LaunchedEffect(Unit) { Log.d("Greeter", "First seen: $name") }
}

// RIGHT — evaluates once per composition slot with no effect/coroutine machinery
@Composable fun Greeter(name: String) {
    remember { Log.d("Greeter", "First seen: $name") }
}
```

## Rules

- **MUST** wrap changing callbacks in `rememberUpdatedState` inside long-lived `LaunchedEffect`s.
- **MUST** key effects on every captured value that should trigger a restart.
- **MUST** use `DisposableEffect` (not `LaunchedEffect { try/finally }`) for non-coroutine subscribers.
- **MUST** wrap per-row `hiltViewModel()`/`viewModel()` calls in `ViewModelStoreScope(key = <stableId>)` inside lazy lists.
- **MUST NOT** use `LaunchedEffect(Unit)` for non-suspending one-shot work (use `remember { }`), or `SideEffect` for per-frame / allocating work.
- **PREFERRED:** `RememberedEffect(key)` over `LaunchedEffect(key)` when non-suspending; `collectAsStateWithLifecycle()` over `LaunchedEffect { flow.collect { } }` (see [collecting-flows-safely](../collecting-flows-safely/SKILL.md)).

## Verification

- [ ] `@TraceRecomposition` shows expected effect runs per key change (zero on unrelated recompositions).
- [ ] Every `DisposableEffect.onDispose` verified to fire on key change AND screen exit/backgrounding.
- [ ] Rapid parent callback updates reach long-lived `LaunchedEffect`s via `rememberUpdatedState`.
- [ ] `ViewModelStoreScope` row VMs log per-row `init` and `onCleared`, not a single shared instance.
- [ ] No allocating `SideEffect` or non-suspending `LaunchedEffect(Unit)` remains.

## References

- Android Developers — Side effects: https://developer.android.com/develop/ui/compose/side-effects
- Android Developers — Lifecycle of composables: https://developer.android.com/develop/ui/compose/lifecycle
- skydoves/compose-effects (`RememberedEffect`, `ViewModelStoreScope`): https://github.com/skydoves/compose-effects
- Sibling skills: [collecting-flows-safely](../collecting-flows-safely/SKILL.md), [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md)
