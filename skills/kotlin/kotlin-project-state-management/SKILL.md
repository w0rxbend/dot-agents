---
name: kotlin-project-state-management
description: Use when choosing, implementing, or reviewing state-holder patterns in a KMP project — ViewModel, shared presenter, MVI, or StateFlow-in-common — including effect handling, UiState modeling, and testability.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.0.0"
---

# Kotlin Multiplatform State Management

Guide for choosing, implementing, and reviewing UI state ownership and production in KMP projects. Covers the invariant state contract, pattern families, platform lifecycle differences, effect handling, `UiState` modeling, and testability.

Out of scope: navigation, data-layer design (`kotlin-data-kmp-data-layer`), full architecture review (`kotlin-project-architecture-review`), and full feature implementation.

## The State-Holder Contract

Every valid state-holder pattern must satisfy all five invariants:

1. **One observable state output**: a single immutable `UiState` stream—not scattered booleans or mutable fields read directly by UI.
2. **Separate one-time effects**: navigation, snackbars, permission prompts, and other one-shot actions are never persistent state and must not replay once consumed.
3. **User actions as inputs**: UI sends events or calls action functions; it never mutates state directly or orchestrates work.
4. **No business rules in rendering**: state holders process inputs, coordinate lower layers, and emit state; composables render.
5. **Platform lifecycle transparency**: behaves correctly across target lifecycle events (Android config changes, iOS view appear/disappear, desktop window focus).

## Pattern Families

### 1. Android ViewModel + `StateFlow` (Android-only / Android-primary)
- **Shape**: AndroidX `ViewModel` holding private `MutableStateFlow<UiState>`, exposing `StateFlow<UiState>`, plus separate `SharedFlow` or `Channel`-backed effects.
- **Use when**: Android-only (or Android-primary with platform wrappers), team knows ViewModel semantics, Jetpack Compose uses `collectAsStateWithLifecycle()` / `collectAsState()`.
- **Provides**: Config-change retention via `viewModelScope`, `hiltViewModel()`, Navigation scoping, `SavedStateHandle`.
- **Constraint & placement**: AndroidX-only (`androidMain`); cannot be used directly in `commonMain` without a KMP ViewModel abstraction.
- **Testability**: Good on JVM via `kotlinx-coroutines-test` (`TestScope`, `runTest`) + `Turbine`/`collectValues()`; inject a `CoroutineScope` or use `ViewModelScenario`/`lifecycle-viewmodel-testing`.

### 2. Shared Presenter / State Machine (`commonMain`)
- **Shape**: Plain Kotlin class in `commonMain` holding `MutableStateFlow<UiState>`, handling actions via functions or a sealed `Action`, emitting effects. Zero AndroidX dependency.
- **Use when**: Multi-target KMP wanting state logic shared and tested once without AndroidX ViewModel in `commonMain`.
- **Lifecycle & placement**: Presenter owns no lifecycle—each platform (`androidMain`, `iosMain`, etc.) creates it, supplies a lifecycle-bound `CoroutineScope`, cancels it on back/destruction, and handles process-death restoration manually (no `SavedStateHandle` by default). On Android, host inside a `ViewModel` to survive config changes; on iOS, wrap in a SwiftUI `ObservableObject` or UIKit VC and cancel on `deinit`/`viewDidDisappear`.
- **Testability**: Excellent—fully testable in `commonTest` with `kotlin.test`, `kotlinx-coroutines-test`, and injected scopes.

### 3. KMP ViewModel Abstraction Libraries
- **Shape**: `ViewModel` in `commonMain` compiling to AndroidX `ViewModel` on Android and lifecycle-aware equivalents on other targets. Official path (as of mid-2025): AndroidX/JetBrains `lifecycle-viewmodel` KMP artifact; evaluate community alternatives for stability, maintenance, and target coverage.
- **Use when**: Want single `commonMain` ViewModel code with per-platform `viewModelScope` and without manual platform lifecycle wiring, and the artifact covers all project targets.
- **Verify**: Declared target coverage, API stability against current AndroidX release notes, and `SavedStateHandle` support on non-Android targets.
- **Testability**: Test in `commonTest` with injected scopes and `kotlinx-coroutines-test`; avoid AndroidX-only test infra if shared coverage is the goal.

### 4. MVI (Model-View-Intent)
- **Shape**: Pattern (not a library; layerable on any option above, or via KMP-compatible libraries like Orbit MVI / MVI Kotlin) using typed `Intent`/`Action` → pure reducer → `State`, plus explicit `Effect`/`SideEffect`.
- **Use when**: Complex, non-trivial state transitions benefiting from strict action → state auditability and pure reducer testing (`(S, Action) -> S'`).
- **Overkill when**: Simple loading/success/error screens or small fast-moving teams where ceremony slows iteration.
- **Watch**: Action subtype proliferation on large screens, effect-vs-state confusion (still wrong under MVI), and full KMP target support in any chosen library.

## Effect Handling

Never model a one-time effect as persistent state—recomposition, rotation, or state restoration will replay it.

```kotlin
// WRONG: errorMessage persists and replays on recomposition/rotation
data class UiState(val items: List<Item>, val errorMessage: String?)

// RIGHT (Option A): persistent state + separate fire-and-forget SharedFlow(replay = 0)
data class UiState(val items: List<Item>, val isLoading: Boolean)
sealed interface UiEffect {
    data class ShowError(val message: String) : UiEffect
    data object NavigateToDetail : UiEffect
}
val uiState: StateFlow<UiState>
val effects: SharedFlow<UiEffect> // replay = 0; collect in LaunchedEffect
```

- **Option A (`SharedFlow(replay = 0)`)**: Emits once to active subscribers; collect in `LaunchedEffect` keyed to composable lifecycle.
- **Option B (nullable state field + explicit "consumed" action)**: Works only with strict discipline; easy to forget clearing.
- **Option C (`Channel(BUFFERED)` + `receiveAsFlow()`)**: FIFO single-subscriber queue preventing dropped effects across lifecycle transitions, at the cost of buffering complexity.
- **Review test**: *"If this screen is recreated, should this still be shown?"* If no, it is an effect.

## `UiState` Modeling

Model screen reality, not repository responses:

```kotlin
// WRONG: mirrors data layer (64 incoherent combinations)
data class UiState(
    val user: User?, val posts: List<Post>?,
    val isLoadingUser: Boolean, val isLoadingPosts: Boolean,
    val userError: Throwable?, val postsError: Throwable?
)

// BETTER: mutually exclusive screen states
sealed interface UiState {
    data object Loading : UiState
    data class Success(val user: User, val posts: List<Post>) : UiState
    data class Error(val reason: ErrorReason, val canRetry: Boolean) : UiState
    data class PartialContent(val user: User, val postsError: String) : UiState
}
```

Rules:
- Immutable (`data class` with `val`s; `sealed interface`/class for distinct substates).
- Never expose raw `Throwable` or raw transport strings—map to presentation error types at the state-holder boundary.
- Never place DTOs, persistence entities, or network response types in `UiState`.
- Represent all real screen states explicitly: loading, success, empty (distinct from loading), error, partial-data, retry-available.
- Avoid boolean flag explosion (3 booleans = 8 states, most incoherent).

## Platform Lifecycle Differences

| Platform | Config changes | State restoration | Scope owner |
|---|---|---|---|
| Android (`ViewModel`) | Survives by default | `SavedStateHandle` | `viewModelScope` |
| Android (shared presenter in `ViewModel`) | Survives via `ViewModel` host | Manual or wrapper `SavedStateHandle` | ViewModel-provided scope |
| iOS (SwiftUI `ObservableObject`) | N/A | Manual (`@AppStorage`, custom) | View owner; cancel on `deinit` |
| iOS (UIKit VC) | N/A | Manual | VC; cancel in `viewDidDisappear`/`deinit` |
| Desktop (Compose Desktop) | Resize does not recreate | Manual | Root composable or explicit scope |
| Web (Compose Web/Wasm) | N/A | Manual or URL-driven | Entry point |

**Implications**: On Android, an unhosted shared presenter resets on rotation (usually wrong for costly screens). On iOS/desktop, uncancelled presenter scopes leak coroutines indefinitely. Never assume Android config-change semantics apply elsewhere, or that iOS memory pressure equals Android process death.

## Review Dimensions

1. **Contract satisfaction** — Flag multiple state streams for one screen, effects in persistent state, business logic in composables, or `MutableStateFlow`/state mutated externally.
2. **Pattern appropriateness** — Flag AndroidX `ViewModel` in `commonMain` without KMP abstraction, unhosted Android shared presenter losing state on rotation, MVI ceremony on simple screens, or undocumented inconsistency across similar screens.
3. **Effect handling** — Flag nullable/boolean effect fields in `UiState`, replaying effects on recomposition/re-entry, or navigation triggers stored as persistent state.
4. **`UiState` shape** — Flag boolean flag explosion, raw `Throwable`/error strings, DTOs/data models in `UiState`, or missing empty/partial/retry states when needed.
5. **Source-set placement** — Flag AndroidX `ViewModel`, `android.os.Bundle`, `Activity`, `UIViewController`, or other platform lifecycle types in `commonMain`.
6. **Scope & lifecycle management** — Flag uncancelled scopes on view destruction (any target), wrong config-change retention on Android, or unclear/inconsistent scope ownership.
7. **Testability** — Flag state transitions testable only via UI/instrumented tests, non-injectable scopes blocking deterministic tests, effects unassertable without UI, or hidden platform-singleton dependencies.

## Severity Framework

- **High**: Effects in persistent state (replay bugs); AndroidX `ViewModel` in `commonMain` without KMP abstraction (breaks non-Android builds); uncancelled presenter scope on view destruction (coroutine leak); external state mutation / public `MutableStateFlow` (breaks UDF); business logic in composables with no state-holder boundary; multiple independent state streams for one screen.
- **Medium**: Android shared presenter not hosted in `ViewModel` (config-change loss); undocumented pattern inconsistency across similar screens; boolean flag explosion; DTOs or raw `Throwable` in `UiState`; transitions only testable via UI/instrumented tests.
- **Low**: Growing but correct state holder (consider splitting screen or extracting domain logic); ceremonial MVI on a simple screen; working but unclear effect mechanism.

## Required Output Format

1. **State management summary**: pattern in use, source-set placement, effect mechanism, `UiState` shape, scope/lifecycle owner per platform.
2. **What is structurally sound**: concrete strengths only.
3. **Issues by dimension**: contract satisfaction; pattern appropriateness; effect handling; `UiState` shape; source-set placement; scope/lifecycle management; testability.
4. **Severity for each issue**: `high` / `medium` / `low`.
5. **Concrete recommendations**: exact effect-handling fixes, `UiState` restructuring, scope/lifecycle fixes, source-set moves, and pattern migration steps.
6. **Suggested target structure**: proposed state holder / effect / `UiState` split if useful.
7. **Open risks**: platform lifecycle edge cases to validate, migration cost, KMP ViewModel library stability caveats.

## References

- Android UI layer: https://developer.android.com/topic/architecture/ui-layer
- Android UI events: https://developer.android.com/topic/architecture/ui-layer/events
- Android state holders & UI state: https://developer.android.com/topic/architecture/ui-layer/stateholders
- Android ViewModel overview: https://developer.android.com/topic/libraries/architecture/viewmodel
- AndroidX Lifecycle KMP releases: https://developer.android.com/jetpack/androidx/releases/lifecycle
- Kotlin coroutines guide: https://kotlinlang.org/docs/coroutines-guide.html
- kotlinx-coroutines-test: https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/
- Compose Multiplatform: https://kotlinlang.org/docs/multiplatform/compose-multiplatform.html
- kotlin.test: https://kotlinlang.org/api/latest/kotlin.test/
