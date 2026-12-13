---
name: gradle-best-practices
description: "Audit a Gradle project against official Gradle best practices, report findings, and propose or apply fixes. Trigger on 'check/audit/lint/review/validate/modernize my Gradle build', 'gradle health check', 'apply/fix Gradle best practices', or Gradle dependency, performance, structure, or task-wiring questions."
license: Apache-2.0
metadata:
  author: gradle
  version: "1.0.1"
  catalog_captured: "2026-09-23"
  catalog_gradle_version: "9.9.0-nightly"
  catalog_verified: "2026-09-23"
  catalog_source: "https://docs.gradle.org/nightly/userguide/best_practices.html"
---

# Gradle Best Practices

Audit Gradle builds (`*.gradle(.kts)`, settings, `gradle.properties`, wrapper config, version catalog, `buildSrc/`/`build-logic/`) against the bundled catalog under `references/`. Read from disk only; never fetch from the network.

## Catalog layers (load minimally)

- `references/detection.md` — entry anatomy, cross-file checks, symptom index (read once in Step 3).
- `references/<category>.md` — 7 files (`general.md`, `structuring-builds.md`, `dependencies.md`, `tasks.md`, `performance.md`, `security.md`, `testing.md`) with title, anchor, severity, `When:`, `Detect`, and `Fix:`. Read only categories selected in Step 2.
- `references/fixes/<anchor>.md` — 48 optional deep-dives (`Rule`, `Fix`, Kotlin DSL `Don't`/`Do`). Open one at a time **only** in Step 6 when `Fix:` is insufficient.

Doc URL: `https://docs.gradle.org/current/userguide/best_practices_<category>.html#<anchor>` (dashes → underscores, e.g. `structuring-builds` → `best_practices_structuring_builds.html`). For the 3 Gradle 9.8+ nightly anchors (`obtain_loggers_via_logging_get_logger`, `favor_collection_properties`, `build-published-artifacts-securely`), use `https://docs.gradle.org/nightly/userguide/…`.

## Modes

- **Audit (default — strictly read-only):** ("check/audit my build", "any issues?") Run Steps 1–5, present report, offer fixes. Never modify files without explicit user approval, even in unattended/single-turn runs.
- **Apply:** ("apply best practices", "fix/modernize my build") Run Steps 1–5, summarize findings, execute Step 6 (straightforward/source fixes directly; structural rewrites require explicit confirmation).

## Step 1: Discover files

Glob and read contents:
- `**/settings.gradle{,.kts}`, `**/build.gradle{,.kts}`, `**/*.gradle{,.kts}`
- `**/gradle.properties`, `**/gradle/wrapper/gradle-wrapper.properties`, `**/gradle/libs.versions.toml`
- `**/buildSrc/**/*.{kt,kts,groovy,java}`, `**/build-logic/**/*.{kt,kts,groovy,java}`

If none found, report not a Gradle project and stop.

## Step 2: Select categories

Read only categories whose precondition holds (count skipped ones as *not applicable* and state why; if any file is missing/unreadable, report and stop — never fall back to memory or web):

| Category | Read when |
|---|---|
| `general.md`, `performance.md` | Always |
| `dependencies.md` | Any `dependencies {}`, `repositories {}`, or version catalog |
| `structuring-builds.md` | >1 project, source files present, `buildSrc/`, or `include(` in settings |
| `tasks.md` | Registers/configures tasks, or task/plugin source in `buildSrc/`/`build-logic/` |
| `security.md` | Wrapper exists (`gradle-wrapper.properties`) or produces archives (`jar`/`war`/`AbstractArchiveTask`) |
| `testing.md` | Defines a custom task type or plugin (skip if only consuming plugins) |

## Step 3: Load detection contract

**Read `references/detection.md` now.** Follow its fixed recipes, cross-file checks, and symptom index without re-deriving checks.

## Step 4: Check project

Record per finding: title, anchor URL, file(s):line(s), one-sentence issue, severity, and the category's `Fix:` line (do not open `references/fixes/` during audit). Violations are non-exclusive — one line can violate multiple practices (e.g. `dependsOn 'foo'` violates both `dont_hardcode_task_names` and `avoid_depends_on`); report each separately.

## Step 5: Present report

If clean, emit **No issues found.** and stop. Otherwise:

```markdown
# Gradle Best Practices Audit

Catalog: bundled — captured [catalog_captured], Gradle [catalog_gradle_version]
Best practices evaluated: N | Not applicable: N

## Summary
| Priority | Count |
|---|---|
| High | N |
| Medium | N |
| Recommendation | N |

## Issues
### [Category]
**[Title]** — [High / Medium / Recommendation]
- **Where:** file.gradle.kts:12
- **Issue:** Concrete problem.
- **Fix:** Concrete change.
- **Reference:** https://docs.gradle.org/current/userguide/best_practices_<category>.html#<anchor>
```

If requested, offer an HTML report at `build/reports/best-practices-audit.html`.

## Step 6: Apply fixes

- **Audit mode:** stop after Step 5 and ask: *"Would you like me to apply any of these fixes? I can propose code changes to your build scripts, settings, properties, version catalog, and `buildSrc/` / `build-logic/` sources."* Do **not** edit without confirmation.
- **Apply mode:** work High → Medium → Recommendation, grouping related edits (e.g. all `repositories {}` moves).

Rules:
- Open `references/fixes/<anchor>.md` only when `Fix:` is ambiguous or you need the `Don't`/`Do` shape (copy the differing shape, not surrounding scaffolding). Five entries (`modularize_builds`, `no_source_in_root`, `favor_composite_builds`, `use_convention_plugins`, `test_custom_types_with_testkit`) use prose specs instead of `Don't`/`Do`.
- **Straightforward fixes** (`org.gradle.caching=true`, `-bin.zip`, `rootProject.name`, `plugins {}`, task `group`/`description`, `.map {}`): edit in place and show diff.
- **Source fixes** (`buildSrc/`/`build-logic/`: `PathSensitivity`, removing `project.` in `@TaskAction`, config `attributes {}`): edit and re-read to confirm compilability.
- **Structural rewrites** (`buildSrc/` → `build-logic/`, modularization, Groovy → Kotlin DSL, convention plugins): present the plan and require **explicit user confirmation** before applying incrementally with checkpoints. If unattended/single-turn, output the structural plan without executing it.
- **Confirm via `Detect`, not just a green build:** re-run the entry's `Detect` check on the changed tree (emptied subproject `gradle.properties` or stringified providers still pass `./gradlew build`). Surface follow-ups (e.g. `FAIL_ON_PROJECT_REPOS`).
- **Read `Fix:` to the end before marking unfixable:** multi-branch fixes (`avoid_depends_on`, `avoid_provider_get_outside_task_action`) require checking every branch and recording why each failed.
- Re-check modified lines for co-located or newly introduced issues. Respect declined fixes.
