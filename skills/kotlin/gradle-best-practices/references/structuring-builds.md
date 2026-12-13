# Structuring Builds

## Do Not Put Source Files in the Root Project · `no_source_in_root` · Medium
When: always (incl. single-project builds with root source).
Detect (det): `src/main/` or `src/test/` at root, or language plugin (`java`, `java-library`, `application`, `groovy`, `kotlin("jvm")`) in root `build.gradle(.kts)`.
Fix: Move `src/` to a subproject with its own build script and `include("…")`. Structural.

## Modularize Your Builds · `modularize_builds` · Recommendation
When: single project or one project mixing unrelated concerns.
Detect (heur): clearly separable concerns (unrelated top-level classes or mixed-layer deps). Name concrete classes/deps to move.
Fix: Propose subprojects wired via `implementation(project(":…"))`. Structural.

## Favor `build-logic` Composite Builds for Build Logic · `favor_composite_builds` · Medium
When: `buildSrc/` exists.
Detect (det): `buildSrc/` with build script or `src/main/`.
Fix: Move to `build-logic/` with own settings + `includeBuild("build-logic")`. Structural.

## Avoid Unintentionally Creating Empty Projects · `avoid_empty_projects` · Medium
When: settings includes a multi-segment path.
Detect (det): `include(":a:b")` (any colon after leading one) where `a/build.gradle(.kts)` is absent, or build script at `a/b/` with none at `a/`. (`project(":a:b").projectDir = …` still synthesizes `:a`.)
Fix: Flat include + `projectDir`: `include(":b"); project(":b").projectDir = file("a/b")`.

## Use Convention Plugins for Common Build Logic · `use_convention_plugins` · Medium
When: >1 project with a build script.
Detect (det where possible): cross-file — any config repeated verbatim in ≥2 scripts (`java {}`, `tasks.withType<JavaCompile>`, `useJUnitPlatform()`, `maxParallelForks`, identical deps, `plugins {}`, `group`/`version`, `repositories {}`).
Fix: Extract to precompiled script plugin under `build-logic/src/main/kotlin/`. Structural.
