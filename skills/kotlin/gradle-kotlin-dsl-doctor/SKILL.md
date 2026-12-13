---
name: gradle-kotlin-dsl-doctor
description: Debug and repair Kotlin + Spring Gradle Kotlin DSL builds (`build.gradle.kts`, `settings.gradle.kts`) with minimal compatible diffs. Use for failing Gradle tasks, plugin/JDK toolchain mismatches, Spring Boot BOM drift, KAPT/KSP/compiler-plugin issues, or broken classpaths; for full build audits use `gradle-best-practices`.
metadata:
  short-description: "Repair Kotlin/Spring builds safely"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/gradle-kotlin-dsl-doctor
---

# Gradle Kotlin DSL Doctor

## Read First
`settings.gradle.kts`, root/module `build.gradle.kts`, `gradle.properties`, `gradle/libs.versions.toml` (or catalogs), `gradle-wrapper.properties`, and exact failing task output.

## Diagnostic Workflow
1. Locate the failing task, first meaningful error line, and stage (plugin resolution, dependency resolution, compile, test, packaging).
2. Classify root cause: plugin resolution/version mismatch, Kotlin DSL syntax/type-safe accessor, dependency/BOM conflict, JDK toolchain/target mismatch, source-set/test runtime, compiler plugin (`plugin.spring`, `plugin.jpa`, KAPT, KSP), or task wiring/multi-module convention.
3. Identify version authority per layer (wrapper, `pluginManagement`, plugins, Spring Boot BOM/`platform`, version catalog, convention plugins, module overrides) to stop recurring drift.
4. Inherit compatible versions from the Spring Boot BOM—remove unnecessary explicit versions before adding new ones.
5. Patch the narrowest file (module-local over global rewrite), preserving catalogs, convention plugins, and build logic; explain the dependency graph if multi-module.
6. Verify with the smallest proving command before full build.

## Kotlin, Spring & Build-Model Checks
- Verify `kotlin("plugin.spring")` (proxies), `kotlin("plugin.jpa")` (entities), JVM target/Java toolchain alignment, `kotlin-reflect`/serialization/coroutines aligned with Kotlin, and KAPT vs. KSP (including generated-source dirs and task ordering).
- Separate declaration errors from variant-selection errors (wrong JVM target, classifier, capability).
- Check `platform(...)` vs. `enforcedPlatform(...)` alongside the Spring Boot BOM (alters conflict resolution).
- Ensure Spring Boot plugin is not applied to library modules publishing plain jars instead of executable jars.
- Check configuration-cache compatibility (eager task access, mutable global state in custom build logic).
- Check dependency locking, verification metadata, and repo policies before changing repos or versions.
- Check test fixtures, included/composite builds, and dependency substitution (local source vs. published binary).
- CI-only failures: compare wrapper version, JDK vendor, `org.gradle.jvmargs`, config-cache flags, and repo credentials before touching dependencies; isolate custom plugin/task Gradle-upgrade breaks from dependency or Kotlin compiler fixes.

## Guardrails
- Never invent dependency/plugin versions, convert Kotlin DSL to Groovy/Maven, or edit unrelated modules.
- Do not hide conflicts with `force` or aggressive exclusions without explicit justification.
- Do not suggest cache clearing as a primary fix when the build model is wrong.

## High-Signal Commands
`./gradlew help` · `./gradlew :module:compileKotlin` · `./gradlew dependencies` · `./gradlew dependencyInsight --dependency <artifact>` · `./gradlew build`

## Output Contract
- `Root cause`: breakage and build stage.
- `Minimal patch`: exact Gradle diff.
- `Why this works`: compatibility rule or Gradle model fact.
- `Verification`: commands in increasing confidence order.
- `Follow-up risk`: only if technical debt remains.
