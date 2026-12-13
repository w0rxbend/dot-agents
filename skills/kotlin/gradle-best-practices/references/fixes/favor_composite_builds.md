# Favor `build-logic` Composite Builds for Build Logic (`favor_composite_builds`)

**Rule:** Put custom plugins and shared build logic in an included composite build (`build-logic/`) rather than `buildSrc/`.

**Fix (structural):** Create `build-logic/` with its own `settings.gradle(.kts)` and plugin project, move sources over, register plugins in `gradlePlugin { plugins { create("...") { id = ...; implementationClass = ... } } }`, and add `includeBuild("build-logic")` to root settings.
