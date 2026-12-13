# Detection

Read once at Step 3. Category files are the fixed check contract — do not re-derive checks.

## Anatomy

`Title · anchor · Severity`:
1. **`When:`** — precondition (unmet → *not applicable*).
2. **`Detect (det|heur):`** — `det` = deterministic match; `heur` = judgment across files (flag only on named evidence; note uncertainty).
3. **Severity** — skill-editorial (docs assign none): `High` (security/build/CC/correctness), `Medium` (maintainability/conventions), `Recommendation` (idioms).
4. **`Fix:`** — change summary quoted in report.

**Examples are not exhaustive:** judge every candidate against the entry's rule.
**Named fix shapes are load-bearing:** `if (plugins.hasPlugin("x"))` is an eager skip, *not* `pluginManager.withPlugin("x")`.

## Cross-file checks (run before reporting / Step 6)

Batch grep by pattern and count distinct build scripts hit. Four entries exist only across file relationships:

| Entry | Comparison |
|---|---|
| `use_convention_plugins` | Same config repeated in ≥2 build scripts |
| `avoid_duplicate_dependencies` | Direct dep also exposed via `api(project(":other"))` |
| `avoid_empty_projects` | Build script at `a/b/` with none at `a/` |
| `use_unique_output_files_and_directories` | ≥2 tasks writing same output path |

## Symptom index

Pointers only — verify `When:` and `Detect` in the category file before reporting. Triggers on presence, absence (**no**), or path.

| Signal | Entry | Category |
|---|---|---|
| `afterEvaluate` | `avoid_after_evaluate` | general |
| `apply plugin:`, `apply(plugin =`, `buildscript {`, `classpath` | `use_the_plugins_block` | general |
| `extensions.getByType(`, `extensions.getByName(` after `apply` | `dont_assume_plugin_order` | general |
| `plugins.hasPlugin(`, `pluginManager.hasPlugin(`, `plugins.findPlugin(` | `dont_assume_plugin_order` | general |
| `.internal.`, `org.gradle.…Internal` | `do_not_use_internal_apis` | general |
| `@Incubating`, `@OptIn` | `consider_use_of_incubating_apis_carefully` | general |
| `project.logger`, `getProject().getLogger()` | `obtain_loggers_via_logging_get_logger` | general |
| `*.gradle` instead of `*.gradle.kts` | `use_kotlin_dsl` | general |
| **no** `rootProject.name` in settings | `name_your_root_project` | general |
| `gradle.properties` in subproject dir | `do_not_use_gradle_properties_in_subprojects` | general |
| `-D`/`-P` flags belonging in `gradle.properties` | `use_the_gradle_properties_file` | general |
| `include(":a:b")` (colon after leading colon) | `avoid_empty_projects` | structuring-builds |
| `a/b/build.gradle{,.kts}` with **no** build script in `a/` | `avoid_empty_projects` | structuring-builds |
| `src/main/` or `src/test/` in root | `no_source_in_root` | structuring-builds |
| `buildSrc/` | `favor_composite_builds` | structuring-builds |
| Repeated block in ≥2 scripts (`java {}`, `tasks.withType`, `plugins {}`, `group`/`version`, `repositories {}`, identical dep) | `use_convention_plugins` | structuring-builds |
| `repositories {` in build script | `set_up_repositories_in_settings` | dependencies |
| Hardcoded `group:artifact:version`, `val fooVersion =`, `ext`/`extra` | `use_version_catalogs` | dependencies |
| Unclear catalog key: generic (`core`/`utils`/`stuff`), cryptic (`gv`), coined (`theJson`) | `name_version_catalog_entries` | dependencies |
| Same GAV in 2 configs, or direct + via `api(project(":other"))` | `avoid_duplicate_dependencies` | dependencies |
| `exclude` in `configurations {` / `configurations.configureEach {` | `apply_exclusions_narrowly` | dependencies |
| Consumable/resolvable config with **no** `attributes {` | `use_attributes_on_configurations` | dependencies |
| Map-form dep (`group:`/`name:`/`version:` or `group =`/`name =`/`version =`) | `single-gav-string` | dependencies |
| `kotlin("stdlib")`, `org.jetbrains.kotlin:kotlin-stdlib` | `dont_depend_on_kotlin_stdlib` | dependencies |
| **no** `content {`/`exclusiveContent {` with multiple repos | `use_content_filtering` | dependencies |
| `outputs.cacheIf`, `outputs.doNotCacheIf` | `use_cacheability_annotations` | tasks |
| `dependsOn` between tasks with actions | `avoid_depends_on` | tasks |
| `.files`, `.asPath`, `.size`, `.isEmpty()`, `.toList()` on `FileCollection` (incl. `fileTree(…).files`) | `avoid_eager_file_collection_apis` | tasks |
| `.resolve()`, `configurations.<name>.files`, `.asFileTree`, `.singleFile` | `dont_resolve_configurations_before_task_execution` | tasks |
| `.get()`, `.getOrElse(`, `.getOrNull()`, `.isPresent` outside `@TaskAction`/`doLast` | `avoid_provider_get_outside_task_action` | tasks |
| Provider passed to `Object`/`String` param (`systemProperty(k, p)`, `args(p)`, `"$p"`) | `avoid_provider_get_outside_task_action` | tasks |
| `project.` inside `@TaskAction`/`doLast {`/`doFirst {` | `dont_access_project_instance_inside_task` | tasks |
| `PathSensitivity.ABSOLUTE` | `default_path_sensitivities` | tasks |
| `tasks.register(`/`create(` with **no** `group` & `description` | `group_describe_tasks` | tasks |
| ≥2 tasks sharing `outputs.dir`/`@OutputDirectory` | `use_unique_output_files_and_directories` | tasks |
| `tasks.getByName("…")`, `tasks.named("…")` with literal name | `dont_hardcode_task_names` | tasks |
| `map {` returning a `Provider` | `map_versus_flatmap` | tasks |
| `Property<List<…>>`, `Property<Set<…>>`, `Property<Map<…>>` | `favor_collection_properties` | tasks |
| `org.gradle.jvmargs` missing `-Dfile.encoding=UTF-8` | `use_utf8_encoding` | performance |
| **no** `org.gradle.caching=true` | `use_build_cache` | performance |
| **no** `org.gradle.configuration-cache=true` | `use_configuration_cache` | performance |
| `File(…).readText()`, `readLines()` at config time | `avoid_computations_in_configuration_phase` | performance |
| `distributionUrl` ending `-all.zip` | `prefer_bin_distribution` | performance |
| `distributionUrl` older than current release | `use_latest_minor_versions` | general |
| **no** `distributionSha256Sum` in `gradle-wrapper.properties` | `validate_gradle_checksum` | security |
| Committed `gradle/wrapper/gradle-wrapper.jar` (advisory; offline-unverifiable) | `validate_wrapper_checksum` | security |
| `exec(`, `ProcessBuilder`, `Runtime.getRuntime().exec`, non-`services.gradle.org` `distributionUrl` | `run_gradle_on_external_projects` | security |
| `: DefaultTask()`, `extends DefaultTask`, `: Plugin<Project>` with **no** `GradleRunner` under `src/` | `test_custom_types_with_testkit` | testing |

**Omitted from index (3 of 48):** `modularize_builds` (whole-tree), `builds_should_be_reproducible` (absent toolchain), `build-published-artifacts-securely` (advisory whenever publishing). Always check all Step 2 categories.
**Hyphenated anchors (2 of 48):** `single-gav-string`, `build-published-artifacts-securely` (other 46 use underscores; keep exact spellings for URLs).
