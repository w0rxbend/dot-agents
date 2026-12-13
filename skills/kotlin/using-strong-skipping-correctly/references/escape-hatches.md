# Strong Skipping Escape Hatches

Complete reference for the four `androidx.compose.runtime` annotations that opt out of default skipping, restartability, memoization, or node-emission groups. Companion to [using-strong-skipping-correctly](../SKILL.md).

## Decision matrix

| Annotation | Target / Retention | Disables | Use when | Avoid when |
|---|---|---|---|---|
| `@NonRestartableComposable` | `FUNCTION`, `PROPERTY_GETTER` / `SOURCE` | Restart scope (`RestartableGroup`) | Trivial internal pass-through wrappers where group bookkeeping costs more than body. | App code (causes parent to rebuild child on every parent recomposition). |
| `@NonSkippableComposable` | `FUNCTION`, `PROPERTY_GETTER` / `SOURCE` | Equality skip guard (`skipToGroupEnd()`) | Side-effect-only composables (telemetry tick, debug overlay) that must run every recomposition. | Masking unstable params or misplaced state reads (fix stability first — see [stabilizing-compose-types](../../stabilizing-compose-types/SKILL.md)). |
| `@DontMemoize` | `EXPRESSION` **only** / `SOURCE` | Auto-`remember(captures)` on a lambda literal | Lambda intentionally captures fresh live state per invocation (measured via `@TraceRecomposition` / Layout Inspector). | Default UI callbacks (causes child to recompose on every parent tick). |
| `@ReadOnlyComposable` | `FUNCTION`, `PROPERTY_GETTER` / `BINARY` | Node emission & call-group bookkeeping | Pure getters reading `CompositionLocal`s / composition state without emitting nodes (e.g., `MaterialTheme.colorScheme`). | Function emits any node (`Text`, `Box`) or launches a coroutine (compile error in Compose ≥ 1.5; runtime crash earlier). |

## `@NonRestartableComposable`

Removes `RestartableGroup` so recomposition flows through from the parent's restart scope.

```kotlin
// RIGHT — trivial internal forwarding wrapper
@NonRestartableComposable
@Composable internal fun ProvideTextStyle(value: TextStyle, content: @Composable () -> Unit) {
    val merged = LocalTextStyle.current.merge(value)
    CompositionLocalProvider(LocalTextStyle provides merged, content = content)
}

// WRONG — app composable; parent now rebuilds UserCard even when `user` is unchanged
@NonRestartableComposable
@Composable fun UserCard(user: User) { /* nontrivial UI */ }
```

## `@NonSkippableComposable`

Removes the parameter-equality skip guard so the body executes on every parent recomposition.

```kotlin
// RIGHT — telemetry tick or debug recomposition counter
@NonSkippableComposable
@Composable fun RecompositionCounter(label: String) {
    val ticks = remember { mutableIntStateOf(0) }
    SideEffect { ticks.intValue++ }
    Text("$label: ${ticks.intValue}", color = Color.Red)
}

// WRONG — papers over unstable User or broken equality; forces rebuild every tick
@NonSkippableComposable
@Composable fun UserHeader(user: User) { Text(user.name) }
```

## `@DontMemoize`

`@Target(AnnotationTarget.EXPRESSION)` only — **does not compile at a type position**. Skips strong skipping's auto-`remember(captures)` for that single lambda literal so it allocates fresh with current captures.

```kotlin
// RIGHT — applied at lambda expression site (call site or val initializer)
@Composable fun TraceClicks(counter: Int, content: @Composable (() -> Unit) -> Unit) {
    content(@DontMemoize { Log.d("Click", "counter = $counter") })
}
val onClick = @DontMemoize { fresh.captures(state) }

// WRONG — default UI callback; fresh lambda fails === and recomposes Button every tick
Button(onClick = @DontMemoize { vm.add(item) }) { Text("add") }

// WRONG — type position does NOT compile (@Target is EXPRESSION, not TYPE)
fun TraceClicks(content: @Composable (@DontMemoize () -> Unit) -> Unit) { /* ... */ }
```

## `@ReadOnlyComposable`

Skips call-group bookkeeping for pure composition readers so they are cheap in defaults/initializers. Emitting any node is forbidden.

```kotlin
// RIGHT — pure CompositionLocal reader
@ReadOnlyComposable
@Composable fun currentLocale(): Locale = LocalConfiguration.current.locales[0]

// WRONG — Text emits a layout node (compile error in Compose >= 1.5)
@ReadOnlyComposable
@Composable fun Header(title: String) { Text(title) }
```

## Verification in `*-composables.txt`

```bash
./gradlew :app:assembleRelease
grep -A1 "MyComposable" app/build/compose_compiler/app-release-composables.txt
```

- `@NonRestartableComposable`: removes `restartable`.
- `@NonSkippableComposable`: removes `skippable`.
- `@ReadOnlyComposable`: adds `readonly` (older compilers) or omits the call group.
- `@DontMemoize`: invisible in `*-composables.txt` — verify at runtime with `@TraceRecomposition` (lambda param reports `Changed` on every tick).

## Sources

- Compose runtime annotations: https://developer.android.com/reference/kotlin/androidx/compose/runtime/package-summary
- Strong Skipping Mode: https://developer.android.com/develop/ui/compose/performance/stability/strongskipping
- `Composable.kt` source: https://cs.android.com/androidx/platform/frameworks/support/+/androidx-main:compose/runtime/runtime/src/commonMain/kotlin/androidx/compose/runtime/Composable.kt
