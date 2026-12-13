# Dependencies

## Declare Dependencies using a single GAV (group:artifact:version) String · `single-gav-string` · Medium
When: any `dependencies {}`.
Detect (det): map-form dep (`group:`/`name:`/`version:` or `group =`/`name =`/`version =`).
Fix: Replace with `"group:name:version"` string.

## Use Version Catalogs to Centralize Dependency Versions · `use_version_catalogs` · Medium
When: any `dependencies {}`.
Detect (det): missing `gradle/libs.versions.toml` with hardcoded dep versions, or versions in `ext`/`extra`/vars (`val fooVersion =`, `def fooVersion =`, `project.ext[`).
Fix: Create `gradle/libs.versions.toml` and use `libs.` accessors.

## Name Version Catalog Entries Appropriately · `name_version_catalog_entries` · Recommendation
When: `gradle/libs.versions.toml` exists.
Detect (det): inspect all `[versions]`/`[libraries]` keys — flag `_` separators, repeated segments (`ktor-ktor-client-core`), TLD prefixes (`com-`/`org-`), generics (`java`/`core`/`module`/`stuff`/`utils`), opaque abbrevs (`gv`/`jl`/`cl`), or article-prefixed camelCase (`theJson`/`myLib`). Test: can an outsider identify the library?
Fix: Rename per coordinate mapping (key defines `libs.` accessor).

## Set up your Dependency Repositories in the Settings file · `set_up_repositories_in_settings` · Medium
When: any `repositories {}`.
Detect (det): `repositories {` in `build.gradle(.kts)` or `buildscript {}`.
Fix: Move to `pluginManagement {}` / `dependencyResolutionManagement {}` in settings (`FAIL_ON_PROJECT_REPOS`).

## Don't Explicitly Depend on the Kotlin Standard Library · `dont_depend_on_kotlin_stdlib` · Recommendation
When: Kotlin plugin applied (`kotlin("jvm")`, `org.jetbrains.kotlin.jvm`, …).
Detect (det): `kotlin("stdlib")` or `org.jetbrains.kotlin:kotlin-stdlib` in `dependencies {}`.
Fix: Delete it (Kotlin plugin adds it).

## Avoid Redundant Dependency Declarations · `avoid_duplicate_dependencies` · Medium
When: any `dependencies {}`.
Detect (det): same `group:artifact` twice — **within one file** (`api` + `implementation`, or `implementation` + redundant `compileOnly`/`runtimeOnly`) or **across files** (declared directly while arriving via `api(project(":other"))` where `other` exposes it via `api`; compare both files).
Fix: Keep widest-scope declaration and delete duplicates.

## Use Content Filtering with multiple Repositories · `use_content_filtering` · Medium
When: ≥2 repos in same `repositories {}`.
Detect (det): ≥2 repos with no `content {` or `exclusiveContent {`.
Fix: Add `content {}`/`exclusiveContent {}` filters per repo.

## Apply Exclusions Narrowly · `apply_exclusions_narrowly` · Medium
When: any `exclude`.
Detect (det): `exclude` in `configurations {`/`configureEach {`, or `exclude(group = "...")`/`exclude group:` without `module`.
Fix: Move onto offending dependency with both `group` and `module`.

## Always Declare Attributes on Consumable and Resolvable Configurations · `use_attributes_on_configurations` · High
When: custom `configurations.consumable(`/ `resolvable(`/ `create(`/ `dependencyScope(`.
Detect (det): missing `attributes {`, or dep targeting named config (`configuration = "..."`, `project(path: ..., configuration: ...)`). Symptom: "Unable to find a matching variant of project".
Fix: Declare matching `attributes {}` on both ends and drop explicit `configuration` name.
