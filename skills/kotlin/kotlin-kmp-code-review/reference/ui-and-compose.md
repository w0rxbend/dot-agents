# Shared UI System, Strings, Compose, and Accessibility

Reference for `kotlin-kmp-code-review`.

## Shared UI System

- Reuse existing shared components, spacing tokens, typography/theme styles, approved colors, and layout/content/empty/loading/error patterns before raw Compose primitives. Extract shared components when a pattern repeats (>1x) without premature over-abstraction.
- *Flag*: raw primitives bypassing project abstractions; hardcoded dimensions/ad hoc styling; inconsistent spacing; duplicated shareable UI; feature styling leaking into the shared design system.

## Strings & Localization

- Use parameterized string resources with proper pluralization, presentation-level number/date/currency formatting, and product-appropriate tone/language/fallbacks.
- *Flag*: hardcoded user-facing strings (labels, buttons, titles, placeholders, errors, toasts/snackbars); missing localization wiring; user-facing strings built in ViewModels/repos/domain; raw backend or developer-centric text shown to users.

## Compose Rules

- **Recomposition**: Prefer smaller composables, state hoisting, `remember` (only where it helps correctness/perf—never mechanically everywhere), `derivedStateOf`, stable UI models, and immutable collections.
  - *Flag*: unstable params; heavy allocations, inline sorting/filtering/mapping/formatting/resource selection, or derived UI data recalculated in composition; lambda churn; oversized composables; missing hoisting/memoization; high-tree `collectAsState`.
- **Side effects (`LaunchedEffect`, `DisposableEffect`, `SideEffect`, `rememberCoroutineScope`, `snapshotFlow`)**:
  - *Flag*: wrong keys; unnecessary restarts; unscoped work from composition; wrong-place flow collection; stale captures; lifecycle leaks; rendering-coupled effects; replay/duplicate event consumption.
- **Lazy layouts/lists**: Require stable keys and extracted item composables.
  - *Flag*: missing keys; expensive per-item work or repeated inline derived state across rows; unstable item models; nested scrolling traps; whole-list recomposition.
- **State observation**: Observe at the narrowest tree level; pass only needed slices to children.
  - *Flag*: top-level broad state passed everywhere; direct repo/use-case reads or raw unshaped flows in composables.
- **Compose API hygiene**:
  - *Flag*: too many params; mixed concerns; unstable/mutable inputs; ambiguous callbacks; multi-branch boolean flags instead of clearer UI models.

## Accessibility & UX Robustness

- Ensure explicit feedback, accessible semantics/click targets, clear loading/empty/error distinction ("no data yet" vs "failed to load"), and recoverable retry paths under slow networks or partial failures.
- *Flag*: missing action feedback; color-only meaning; confusing disabled states; degraded-state dead ends without retry/guidance; inaccessible semantics or click targets.
