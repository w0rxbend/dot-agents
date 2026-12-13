# Tasks

Read only if build registers/configures tasks or has task/plugin source in `buildSrc/`/`build-logic/`.

## Avoid DependsOn · `avoid_depends_on` · Medium
When: any `dependsOn`.
Detect (det): `dependsOn` targeting a task with `@TaskAction`/`doLast`/`doFirst` (not lifecycle `build`/`check`/`assemble`).
Fix: **Artifact flows:** wire producer output to consumer input (`inputs.file(tasks.named<T>("produce").map { it.outputFile })`) and delete `dependsOn`. **Pure ordering (no artifact):** fold shared logic into helper called by both tasks if always needed together; `finalizedBy` if always trailing producer; `mustRunAfter` if ordering only when both scheduled. Check pure-ordering branches before calling unfixable.

## Favor `@CacheableTask` and `@DisableCachingByDefault` over `cacheIf(Spec)` and `doNotCacheIf(String, Spec)` · `use_cacheability_annotations` · Medium
When: custom task type exists.
Detect (det): `outputs.cacheIf` or `outputs.doNotCacheIf`.
Fix: Annotate class `@CacheableTask` or `@DisableCachingByDefault(because = "…")`; remove per-instance call.

## Group and Describe custom Tasks · `group_describe_tasks` · Recommendation
When: build registers a task.
Detect (det): `tasks.register(`/ `create(` or custom task class lacking `group` and `description`.
Fix: Set `group` and `description` in registration or constructor.

## Do not call `get()` on a Provider outside a Task action · `avoid_provider_get_outside_task_action` · High
When: build uses providers/lazy properties.
Detect (det): `.get()`, `.getOrElse(`, `.getOrNull()`, `.isPresent` on `Provider`/`Property` (or `layout.buildDirectory.get()`) outside `@TaskAction`/`doLast`.
Fix: Chain with `.map {}`, **and check receiver type:** `Provider`/`Property` APIs (`Directory.file(Provider)`, `.set(…)`, `from(…)`) accept providers lazily; `Object`/`String`/`Any` APIs (`systemProperty`, `environment`, `args`, `extra[…]`, `"$p"`) silently call `toString()` — resolve those inside `doFirst { systemProperty("k", p.get()) }`.

## Don't resolve Configurations before Task Execution · `dont_resolve_configurations_before_task_execution` · High
When: build passes a configuration to a task.
Detect (det): `.resolve()`, or assigning `configurations.<name>.files`/`.asFileTree`/`.singleFile` during configuration.
Fix: Declare `@InputFiles ConfigurableFileCollection` and wire via `.from(…)`.

## Avoid using eager APIs on File Collections · `avoid_eager_file_collection_apis` · High
When: build uses file collections/configurations.
Detect (det): `.size`, `.isEmpty()`, `.files`, `.asPath`, `.toList()`, or `+` on `Configuration`/`FileCollection` outside task action.
Fix: Pass unresolved; inspect inside task action.

## Use `@PathSensitivity.NONE` for file inputs and `@PathSensitivity.RELATIVE` for directories · `default_path_sensitivities` · Medium
When: custom task with file/directory inputs.
Detect (det): `PathSensitivity.ABSOLUTE`, `PathSensitivity.NAME_ONLY`, or `@InputFile`/`@InputFiles`/`@InputDirectory` without `@PathSensitive` (defaults to `ABSOLUTE`).
Fix: `@PathSensitive(NONE)` on `@InputFile`, `RELATIVE` on `@InputDirectory`.

## Use unique output files and directories · `use_unique_output_files_and_directories` · Medium
When: ≥2 tasks declare outputs.
Detect (det): ≥2 tasks whose `@OutputDirectory`/`outputs.dir` resolve to the same path.
Fix: Give distinct output paths or `@OutputFile` names.

## Don't hardcode Task names unless they are documented as Public API · `dont_hardcode_task_names` · Recommendation
When: build looks up tasks by name.
Detect (heur): `tasks.named("...")`/`getByName("...")` with **string literal**. Do **not** flag by-type (`tasks.withType<JavaCompile>()`) or public constants (`JavaPlugin.COMPILE_JAVA_TASK_NAME`). Report literal and why it looks internal.
Fix: Use plugin DSL; else task type, provider, or public constant.

## Don't access a `Project` instance during Task Execution · `dont_access_project_instance_inside_task` · High
When: custom task or `doLast`/`doFirst`.
Detect (det): `project.` inside `@TaskAction`/`doLast {`/`doFirst {`.
Fix: Capture values in `@Input` properties during configuration; read in action.

## Wire lazy task outputs using `map` and `flatMap` · `map_versus_flatmap` · Medium
When: one task consumes another's output.
Detect (det): `.get()` inside `map {`/`flatMap {`, `provider { someTask.get().output.get() }`, or `map { it.property.get() }`.
Fix: `flatMap` for `Provider`-typed task output, `map` to transform value.

## Favor collection property types over a `Property` holding a collection · `favor_collection_properties` · Medium
When: custom task, extension, or plugin with properties.
Detect (det): `Property<Collection|Iterable|List|Set|Map<…>>`, or plain `List`/`Set`/`Map` task inputs (Gradle rejects `Property<List<T>>`, so `Collection`/`Iterable`/plain fields survive).
Fix: Use `ListProperty`/`SetProperty`/`MapProperty` with `add`/`addAll`/`put`.
