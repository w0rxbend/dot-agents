---
name: kotlin-ui-compose-multiplatform
description: Use when designing, implementing, or reviewing shared UI in Compose Multiplatform projects, including state-driven architecture, composable decomposition, layout/modifier discipline, adaptive behavior, and previewable shared UI in common source sets.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.2.0"
---

# Compose Multiplatform UI

Strict guide for designing, implementing, and reviewing shared Compose Multiplatform UI. Treat Compose UI as part of app architecture—not just screens and widgets.

## Defaults & KMP Structure

Place shared composables, shared UI state models, and reusable components in shared source sets (e.g., `composeApp/src/commonMain/kotlin`) when valid across targets; keep bootstrapping, window integration, and OS hooks in platform source sets (`androidMain`, `iosMain`, etc.). Do not assume Android-only behavior as the shared default, and do not duplicate shared UI across targets without a real platform difference.

Defaults: immutable state-driven rendering, deliberate state hoisting, isolated side effects, rendering-only composables, structured window-size adaptation, and common `@Preview` support.

## Review Dimensions

1. **State-driven UI** — Render declaratively from explicit immutable state with clear ownership; composables never fetch dependencies ad hoc. **Flag**: composables fetching/mutating state from unrelated places, scattered booleans instead of a coherent model, hidden mutable state driving rendering.
2. **State hoisting** — Hoist state when multiple composables coordinate it; keep truly local state local; keep callbacks and ownership traceable. **Flag**: sibling composables coordinating via hidden shared state, screen-critical state trapped in leaf components, skipped hoisting causing duplication across the tree.
3. **State lifespans & saveability** — Distinguish ephemeral widget state, longer-lived screen state, and business-critical state; use saveable state intentionally.
   - **KMP gotcha**: `rememberSaveable` with `Bundle`-based serialization is Android-specific—iOS, desktop, and web differ or lack equivalent process-recreation restoration. Verify platform-appropriate persistence rather than assuming `rememberSaveable` is universal.
   - **Flag**: important UI state lost on any target, trivial widget state over-elevated, long-lived state modeled as disposable widget state, or `rememberSaveable` with Android serializers in shared code without a non-Android fallback.
4. **Side-effect discipline** — Isolate side effects deliberately so rendering stays pure and recomposition cannot retrigger navigation, analytics, toasts, or one-off actions. **Flag**: side effects triggered directly from unstable composable paths, duplicated work on recomposition, opaque business/navigation effects.
5. **UI architecture & layering** — Composables handle rendering and interaction; state holders sit between UI and lower layers; UI models are shaped for presentation. **Flag**: UI calling repositories directly, DTOs or persistence models reaching rendering code, screen composables owning orchestration, parsing, or business rules inline.
6. **Composable decomposition** — Break large screens into meaningful subcomposables, extract repeated visual patterns, and keep boundaries clear. **Flag**: monolithic single-file screens owning structure/state/rendering inline, duplicated UI patterns, unclear component ownership.
7. **Layout structure** — Choose layout primitives intentionally (`Row`, `Column`, `Box`, lazy lists/grids for scrolling collections) with readable nesting and scalable app shells. **Flag**: tangled nesting, brittle container choices, improvised scrolling/content structure.
8. **Modifier discipline** — Keep modifier chains readable with intentional ordering across sizing, padding, click handling, offsets, scrolling, and semantics. **Flag**: order-induced accidental behavior, trial-and-error layout reasoning, giant opaque modifier chains hiding adaptive/interaction behavior.
9. **Adaptive layout readiness** — Evaluate *structural readiness* for compact, medium, expanded, and multi-pane layouts early (this skill checks structural readiness rather than prescribing full canonical list-detail/supporting-pane/multi-window frameworks). **Flag**: rigid phone-only layouts, large windows merely stretching phone UI, adaptation requiring tearing apart the composable tree.
10. **Window-size-driven UI decisions** — Express major shell/layout decisions through structured size-class APIs (`rememberWindowAdaptiveInfo()`, `WindowWidthSizeClass`), centralized so window size is read in one place while preserving the feature's mental model across widths. **Flag**: hardcoded pixel/dp breakpoints, inconsistent adaptive rules across screens, fragmented layout branches.
11. **Previewability** — Support `@Preview` in `commonMain` (with `ui-tooling-preview`) so reusable components, key screen states, and adaptive variants iterate independently without full app bootstrap. **Flag**: requiring full app runs for every UI edit, entangled unpreviewable screens, hard-to-inspect visual states.
12. **Accessibility & semantics** — Support TalkBack (Android) and VoiceOver (iOS via Compose Multiplatform semantics bridge): provide `contentDescription` on icon-only buttons and image-only interactive elements; use `clearAndSetSemantics` cautiously (it silences all descendant content); make `semantics { }` merging explicit for logical groups (e.g., cards); verify focus order after adaptive rearrangements; maintain text contrast and touch target sizes across compact and expanded states. **Flag**: missing `contentDescription`, unaudited `clearAndSetSemantics {}`, adaptive focus traps or broken reading order, visible-vs-semantic drift, omitted semantics on adaptive screens.
13. **Shared-vs-platform UI boundary** — Keep shared composables platform-agnostic and platform startup, window integration, and OS hooks outside `commonMain`. **Flag**: platform bootstrapping or platform-only APIs in `commonMain`, or platform-specific visuals/lifecycle shaping shared UI unnecessarily.
14. **Testability** — Decompose composables for behavior/semantics validation in common UI tests where appropriate, verify state-holder logic outside UI, and let previewability and testability reinforce each other. **Flag**: manual-run-only validation, monolithic untestable composables, state behavior inferred only through large end-to-end paths.

## Severity & Anti-Patterns

- **High** (architectural drift or broken UI): business logic in composables; no clear state owner or hidden mutable state driving rendering; side effects from unstable rendering paths; platform-only APIs in shared UI; layouts built only for one narrow phone size.
- **Medium** (maintenance cost): weak or absent state hoisting; oversized/giant screen composables; tangled layout structure; modifier order causing brittle behavior or long opaque chains; inconsistent adaptive behavior; poor previewability; simple UI only testable via large integration paths.
- **Low** (worth improving): cleaner composable boundaries; broader preview coverage; simpler modifier chains; more centralized adaptive branches.

## Required Output Format

Be direct and practical. Never praise UI just because it renders; state clearly why weak design fails.

1. **UI summary**: state model, composable structure, layout/modifier approach, adaptive strategy, preview strategy, shared/platform boundary.
2. **What is structurally sound**: concrete strengths only.
3. **Issues by review dimension**: state-driven UI; state hoisting; state lifespans/saveability; side effects; UI architecture/layering; composable decomposition; layout structure; modifier discipline; adaptive readiness; window-size-driven decisions; previewability; accessibility/semantics; shared-vs-platform boundary; testability.
4. **Severity for each issue**: `high` / `medium` / `low`.
5. **Concrete recommendations**: exact restructuring steps, state to hoist, logic to move out of composables, layout/modifier simplifications, where adaptive branches belong, previewability/testability improvements.
6. **Suggested target structure**: proposed screen / component / state / preview split if useful.
7. **Open risks**: migration cost, visual/regression risk, platform-specific constraints still to validate.

## References

- Jetpack Compose docs: https://developer.android.com/develop/ui/compose/documentation
- Compose Multiplatform first app: https://kotlinlang.org/docs/multiplatform/compose-multiplatform-create-first-app.html
- Compose Multiplatform layout basics: https://kotlinlang.org/docs/multiplatform/compose-layout.html
- Compose Multiplatform modifiers: https://kotlinlang.org/docs/multiplatform/compose-layout-modifiers.html
- Compose Multiplatform adaptive layouts: https://kotlinlang.org/docs/multiplatform/compose-adaptive-layouts.html
- Compose Multiplatform previews: https://kotlinlang.org/docs/multiplatform/compose-previews.html
- Android Compose state: https://developer.android.com/develop/ui/compose/state
- Android Compose accessibility: https://developer.android.com/develop/ui/compose/accessibility
