# Performance

## Use UTF-8 File Encoding · `use_utf8_encoding` · Medium
When: always.
Detect (det): root `gradle.properties` `org.gradle.jvmargs` missing `-Dfile.encoding=UTF-8` (or absent).
Fix: Add `-Dfile.encoding=UTF-8` to `org.gradle.jvmargs` in root `gradle.properties`.

## Use the Build Cache · `use_build_cache` · Medium
When: always.
Detect (det): root `gradle.properties` lacks `org.gradle.caching=true` or sets `false`.
Fix: Add `org.gradle.caching=true` to root `gradle.properties`.

## Use the Configuration Cache · `use_configuration_cache` · High
When: always.
Detect (det): root `gradle.properties` lacks `org.gradle.configuration-cache=true` or sets `false`.
Fix: Add `org.gradle.configuration-cache=true`, run build, fix surfaced issues.

## Avoid Expensive Computations in Configuration Phase · `avoid_computations_in_configuration_phase` · High
When: always.
Detect (heur): heavy work at script top level or inside `tasks.register`/`create` config blocks (`File(...).readText()`, `readLines()`, `Files.`, `URL(...)`, eager `exec`/`providers.exec`, `Thread.sleep`, file loops).
Fix: Move to `@TaskAction` or lazy `Provider` with declared inputs.

## Prefer the `-bin` Gradle Distribution · `prefer_bin_distribution` · Recommendation
When: wrapper exists.
Detect (det): `distributionUrl` in `gradle-wrapper.properties` ends with `-all.zip`.
Fix: Re-run `:wrapper` at current version with `--distribution-type=bin` and `-bin` `distributionSha256Sum` (never hand-edit).
