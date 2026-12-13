---
name: auditing-compose-performance
description: Use this skill to run an end-to-end Jetpack Compose performance audit when symptoms are broad ("the app feels sluggish", "scroll is rough everywhere", "we're starting a perf sprint", "what should we fix first?"). Orchestrates the four-phase Measure → Diagnose → Fix → Verify loop across release-mode/R8/Baseline Profile checks, Compose Compiler reports, runtime tracing, and focused sibling Compose skills, producing a written audit report with Before/After Macrobenchmark numbers. Use for a perf sprint kickoff, pre-release perf gate, onboarding to a perf-troubled codebase, or when the user mentions "audit", "perf review", "perf sprint", "where do I start", or wants a written deliverable without a specific symptom yet.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - audit
  - orchestrator
  - perf-sprint
  - measure-diagnose-fix-verify
  - baseline-profile
  - macrobenchmark
  - compose-compiler-reports
  - stability
---

# Auditing Compose Performance — Measure → Diagnose → Fix → Verify

Entry point for broad Compose performance problems ("the app feels sluggish", "scroll is rough everywhere", "where do we start?"). Sequence the four phases in strict order — **Measure → Diagnose → Fix → Verify** — delegating targeted fixes to sibling skills and finishing with a written audit report.

**Core principle:** Perf work without measurement is guessing. Measure only on **release + R8 + a real physical device**. **DO NOT** chase 100% skippability — skippability is a compiler diagnostic, not a KPI; the goal is `FrameTimingMetric` and `StartupTimingMetric` improvement.

## When to use / When NOT to use

- **Use** for broad sluggishness, perf sprint kickoffs, pre-release perf gates, onboarding to a perf-troubled codebase, or when a written audit report is requested.
- **Do NOT use** when a specific symptom is already named (jump directly to the matching sibling skill below), when only a single untemplated fix is wanted, or when the release build cannot compile yet (fix release signing/build first).

## Prerequisites

- Release variant builds cleanly (`./gradlew assembleRelease`).
- Physical Android device (emulator timings are not representative).
- Macrobenchmark module present (or ready to add via the AGP 8.2+ Baseline Profile Generator template).
- Repo accepts committed Baseline Profile and stability baseline files.
- Tooling: Compose Compiler 1.5.5+ (`stabilityConfigurationFile`), Kotlin 2.0.20+ (Strong Skipping default), AGP 8.2+. Optional: feature branch for one PR per fix.

## Workflow

Run all four phases in order. After **each** Phase 3 fix, return to Phase 1 (re-measure) and Phase 2 (re-diagnose) before applying the next fix.

### Phase 1 — Measure (baseline BEFORE any code changes)

- [ ] Verify the **release** variant is the measurement target (debug builds run interpreted/Live Literals and lie).
- [ ] Verify **R8** is enabled in full mode (`proguard-android-optimize.txt`, resource shrinking on, trusting library consumer rules).
- [ ] Generate/refresh the **Baseline Profile** via the Baseline Profile Generator module.
- [ ] Capture **cold startup** with `MacrobenchmarkRule` + `StartupTimingMetric` under `CompilationMode.Partial(BaselineProfileMode.Require)` (≥10 iterations).
- [ ] Capture **scroll** `FrameTimingMetric` (P50, P90, P99) on the suspect surface (≥5 iterations, same device).
- [ ] Record all numbers in the audit report's **Baseline (Phase 1)** section before editing code.

```kotlin
@Test fun feedScroll() = rule.measureRepeated(
    packageName = "com.example",
    metrics = listOf(FrameTimingMetric()),
    iterations = 5,
    startupMode = StartupMode.WARM,
    compilationMode = CompilationMode.Partial(BaselineProfileMode.Require),
) {
    startActivityAndWait()
    device.findObject(By.res("feed")).fling(Direction.DOWN)
}
```

### Phase 2 — Diagnose (turn symptoms into named causes)

- [ ] Enable **Compose Compiler reports** for the **release** variant (`reportsDestination` / `metricsDestination`).
- [ ] Read `<module>-composables.txt` (list restartable-not-skippable composables and blocking unstable parameters) and `<module>-classes.txt` (list unstable classes and offending fields: `var`, unstable type, interface).
- [ ] For surprising verdicts (`runtime`, `unknown`), walk the 12-phase algorithm in [understanding-stability-inference](../understanding-stability-inference/SKILL.md).
- [ ] Inspect recomposition + skip counts in **Layout Inspector** (debug) to spot high-count/low-skip hotspots.
- [ ] For release-grade tracing (Layout Inspector cannot attach to release builds), instrument top hotspots with `@TraceRecomposition` (`compose-stability-analyzer`) or `androidx.compose.runtime:runtime-tracing` in Perfetto.
- [ ] Rank issues by **frequency × cost** (a hot `LazyColumn` row beats a 10× recomposition on a one-off settings screen), never by compiler-report severity alone.
- [ ] Populate the report's **Diagnosis (Phase 2)** section: top-5 hotspots and counts of restartable-not-skippable composables, unstable classes, and phase-misplaced reads.

### Phase 3 — Fix (one named cause per PR, re-measure between fixes)

Read the relevant skill's prerequisites and verification checklist before editing, apply one minimal-diff fix, then re-run Phase 1 + Phase 2 and log the Macrobenchmark delta:

- [ ] Unstable types (`data class`, `List`/`Set`/`Map`, `LocalDateTime`) → [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)
- [ ] Strong Skipping audit (verify enabled, lambda captures, `@DontMemoize` / `@NonSkippableComposable`) → [using-strong-skipping-correctly](../using-strong-skipping-correctly/SKILL.md)
- [ ] Animated/scroll state reads in Composition (`offset { }`, `graphicsLayer { }`, `drawBehind { }`) → [deferring-state-reads](../deferring-state-reads/SKILL.md)
- [ ] `derivedStateOf` misuse (missing `remember`, stale non-state captures, input ≈ output) → [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md)
- [ ] Subcomposition in hot paths (`SubcomposeLayout`, `BoxWithConstraints`, nested `Scaffold`) → [avoiding-subcomposition-pitfalls](../avoiding-subcomposition-pitfalls/SKILL.md)
- [ ] Lazy list `key`, `contentType`, `Modifier.animateItem()`, hoisting allocations → [optimizing-lazy-layouts](../optimizing-lazy-layouts/SKILL.md)
- [ ] Lazy prefetch tuning (`LazyLayoutCacheWindow`, `NestedPrefetchScope`) — **only** if Compose Foundation 1.10+ pausable-prefetch defaults still drop frames at high scroll velocity.
- [ ] Custom modifiers using `Modifier.composed { }` → migrate to `Modifier.Node` + `ModifierNodeElement` to avoid per-call-site composable scopes.
- [ ] Modifier chain order bugs (`clip` after `background`, oversized click targets) → [ordering-modifier-chains](../ordering-modifier-chains/SKILL.md)
- [ ] Lifecycle-unsafe flows (`collectAsState` → `collectAsStateWithLifecycle`, hoist `Flow<T>` params, `.conflate()`/`.distinctUntilChanged()`) → [collecting-flows-safely](../collecting-flows-safely/SKILL.md)
- [ ] Effect API selection (`LaunchedEffect`, `DisposableEffect`, `SideEffect`, `rememberUpdatedState`) → [using-efficient-effects](../using-efficient-effects/SKILL.md)

### Phase 4 — Verify (lock in gains)

- [ ] Regenerate the **Baseline Profile** so optimized code paths are captured; commit `app/src/main/generated/baselineProfiles/baseline-prof.txt` (or module equivalent).
- [ ] Re-run Macrobenchmarks and record Before/After P50/P90/P99 and cold startup deltas in **Verification (Phase 4)**.
- [ ] Enable a **CI stability gate**: run `:stabilityDump` once, commit `app/stability/*.stability` baselines, and gate PRs on `:stabilityCheck`.
- [ ] Save and circulate the written audit report (`docs/perf-audit-<date>-<module>.md`). **MUST NOT** close the audit without it.

## Audit report template

Save to `docs/perf-audit-<date>-<module>.md` (or the repo's report location):

```markdown
# Compose Performance Audit — <date> — <module>

## Environment
- Compose UI / Compiler / Kotlin / AGP: <versions>
- Device: <model> / <API>

## Baseline (Phase 1)
- Cold startup median: <ms>
- Scroll FrameTimingMetric (P50/P90/P99): <ms> / <ms> / <ms>
- Baseline Profile present: yes/no

## Diagnosis (Phase 2)
- Restartable-not-skippable composables: <count>
- Unstable classes: <count>
- Top 5 recomposition hotspots: <list>
- Phase-misplaced reads: <count>

## Fixes applied (Phase 3)
| Skill | Change | Files | Macrobench delta |
| --- | --- | --- | --- |
| stabilizing-compose-types | wrap List<Snack> with ImmutableList | feed/SnackList.kt | scroll P90 18ms → 12ms |
| deferring-state-reads | offset(x.dp) → offset { } | hero/Hero.kt | scroll P99 33ms → 19ms |

## Verification (Phase 4)
- Cold startup median: <ms> (Δ <ms>)
- Scroll FrameTimingMetric (P50/P90/P99): <ms> / <ms> / <ms> (Δ ...)
- Baseline Profile regenerated: yes
- CI stability gate active: yes / no

## Open items / follow-ups
- <list>
```

## Anti-patterns (WRONG vs RIGHT)

- **Guessing without a baseline:**
  - *WRONG:* "Scroll feels rough — let me wrap `List` in `ImmutableList` and add `@Immutable` everywhere." (Unfalsifiable without Phase 1 numbers.)
  - *RIGHT:* Capture Macrobenchmark P50/P90/P99 → read compiler report → apply one targeted fix → re-measure and log the delta.
- **Bundling unrelated fixes in one PR:**
  - *WRONG:* One "perf improvements" PR mixing stability changes, `Modifier.Node` migrations, `graphicsLayer` deferral, and Baseline Profiles. (Mixed deltas cannot be attributed or bisected.)
  - *RIGHT:* One PR per focused skill, each with its own Before/After Macrobenchmark delta linked from the Phase 3 table.
- **Treating skippability as a KPI:**
  - *WRONG:* "Got `composables.txt` skip rate from 71% to 100%. Audit done." (100% skippable trees still drop frames in Layout/Draw.)
  - *RIGHT:* "Scroll P90 dropped 18ms → 11ms; cold startup median dropped 820ms → 610ms. Skip rate rose as a side effect."

## Compose version requirements

| Capability | Min version |
| --- | --- |
| Strong Skipping default ON | Kotlin 2.0.20+ |
| `LazyLayoutCacheWindow` | Compose Foundation 1.9+ |
| Pausable composition in lazy prefetch (default) | Compose Foundation 1.10+ |
| `stabilityConfigurationFile` DSL | Compose Compiler 1.5.5+ |
| Baseline Profile Generator template | AGP 8.2+ |
| R8 full mode default | AGP 8.0+ |
| `Modifier.animateItem()` GA | Compose UI 1.7+ |
| `rememberGraphicsLayer()` | Compose UI 1.7+ |

## Mandatory rules & Verification

- **MUST** run all four phases in order on **release + R8 + real device**; record Phase 1 numbers before any code change.
- **MUST** scope each Phase 3 fix to one named cause, read that skill's prerequisites/checklist first, and re-measure between fixes.
- **MUST** regenerate & commit the Baseline Profile, commit `app/stability/*.stability` baselines with CI `stabilityCheck`, and save the written audit report.
- **MUST NOT** chase 100% skippability; rank hotspots by **frequency × cost** and prefer one PR per skill.
- **Done when:** Phase 1–4 sections and Phase 3 per-fix deltas are populated in the report, Baseline Profile + stability baselines are committed, and cold startup median + scroll P90 improved or held steady (with any regression explained in Open items).

## References

- Sibling skills: [understanding-stability-inference](../understanding-stability-inference/SKILL.md), [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md), [using-strong-skipping-correctly](../using-strong-skipping-correctly/SKILL.md), [deferring-state-reads](../deferring-state-reads/SKILL.md), [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md), [avoiding-subcomposition-pitfalls](../avoiding-subcomposition-pitfalls/SKILL.md), [optimizing-lazy-layouts](../optimizing-lazy-layouts/SKILL.md), [ordering-modifier-chains](../ordering-modifier-chains/SKILL.md), [collecting-flows-safely](../collecting-flows-safely/SKILL.md), [using-efficient-effects](../using-efficient-effects/SKILL.md).
- Android Developers — [Performance](https://developer.android.com/develop/ui/compose/performance), [Stability](https://developer.android.com/develop/ui/compose/performance/stability), [Phases](https://developer.android.com/develop/ui/compose/performance/phases), [Baseline Profiles](https://developer.android.com/develop/ui/compose/performance/baseline-profiles).
- Ben Trengrove — [Why test perf in release](https://medium.com/androiddevelopers/why-should-you-always-test-compose-performance-in-release-4168dd0f2c71); Chris Banes — [Composable metrics](https://chrisbanes.me/posts/composable-metrics/); skydoves — [compose-performance](https://github.com/skydoves/compose-performance).
