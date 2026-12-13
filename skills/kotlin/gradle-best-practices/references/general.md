# General

## Use Kotlin DSL · `use_kotlin_dsl` · Recommendation
When: always.
Detect (det): `build.gradle` or `settings.gradle` (no `.kts`).
Fix: Convert to `.gradle.kts` one script at a time. Structural — plan first.

## Use the Latest Minor Version of Gradle · `use_latest_minor_versions` · Medium
When: wrapper exists.
Detect (heur): `distributionUrl` version in `gradle-wrapper.properties`. Flag only if clearly old (superseded major or several minors behind); report found version without guessing "latest".
Fix: Upgrade to latest minor of current major via `gradle-wrapper-upgrade` skill (never hand-edit `gradle-wrapper.properties`), then update plugins.

## Apply Plugins Using the `plugins` Block · `use_the_plugins_block` · Medium
When: always.
Detect (det): `apply plugin:`, `apply(plugin =`, or `buildscript {` with `classpath`.
Fix: Use `plugins { id("…") }` and remove `buildscript {}` classpath entry.

## Don't Assume your Plugin is Applied after Another · `dont_assume_plugin_order` · Medium
When: `buildSrc/`/`build-logic/` or script configuring another plugin's extensions.
Detect (heur): `extensions.getByType(`/`getByName(` or configuring another plugin's extension at top-level `apply` (incl. `subprojects {}`/`allprojects {}`). Check guard type: `pluginManager.withPlugin("id") {}` is valid; eager `plugins.hasPlugin`/`pluginManager.hasPlugin`/`plugins.findPlugin` silently skip and are violations.
Fix: Replace eager `hasPlugin` with `pluginManager.withPlugin("id") {}`, or apply required plugins via `pluginManager.apply("id")`.

## Do Not Use Internal APIs · `do_not_use_internal_apis` · High
When: `buildSrc/`/`build-logic/` source or scripts importing Gradle types.
Detect (det): `org.gradle.….internal.` imports/FQNs, or types ending `Internal` (`AttributeContainerInternal`) or `Impl`.
Fix: Use public API; if none exists, copy needed logic into project.

## Set Build Flags in `gradle.properties` · `use_the_gradle_properties_file` · Medium
When: always.
Detect (heur): `org.gradle.*` flags missing from root `gradle.properties` while passed via `-D`/`-P` in scripts/docs, or missing root `gradle.properties` when flags are needed (`performance.md`).
Fix: Move flags to root `gradle.properties` (`key=value` per line).

## Name Your Root Project · `name_your_root_project` · Medium
When: settings file exists (missing settings is its own finding).
Detect (det): no `rootProject.name` in `settings.gradle(.kts)`.
Fix: Add `rootProject.name = "…"` after `pluginManagement {}`/`plugins {}`.

## Do not use `gradle.properties` in subprojects · `do_not_use_gradle_properties_in_subprojects` · Medium
When: >1 project.
Detect (det): `gradle.properties` outside root project or included build root.
Fix: Move values to root `gradle.properties` and **delete** subproject file (emptying doesn't fix). Use convention plugin for per-project config.

## Avoid `afterEvaluate` · `avoid_after_evaluate` · High
When: always.
Detect (det): `afterEvaluate` anywhere in scripts or build logic.
Fix: Use lazy `Property`/`Provider` wiring and `pluginManager.withPlugin`.

## Consider use of `@Incubating` APIs carefully · `consider_use_of_incubating_apis_carefully` · Recommendation
When: build logic/scripts using recent Gradle APIs.
Detect (heur): `@Incubating` APIs or `@OptIn` suppressions. Flag load-bearing uses as maintenance risk.
Fix: Document incubating APIs and why; re-check each Gradle upgrade.

## Obtain Loggers via `Logging.getLogger(Class)` outside of Tasks · `obtain_loggers_via_logging_get_logger` · Medium
When: `Plugin`, `BuildService`, or non-`Task` build logic that logs.
Detect (det): `project.logger`/`getProject().getLogger()` outside tasks; bare `logger` in `Plugin.apply`/`BuildService` without `Logging.getLogger(…::class.java)`; `@Inject`-ed `Logger`. (`Task.getLogger()`/task `logger` are valid.)
Fix: Declare `private val logger = Logging.getLogger(TheClass::class.java)` in companion object.
