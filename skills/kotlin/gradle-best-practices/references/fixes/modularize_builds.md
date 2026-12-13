# Modularize Your Builds (`modularize_builds`)

**Rule:** Split source into focused subprojects so Gradle can avoid and parallelize work.

**Fix (structural — plan & confirm first):** Propose subprojects (`app/`, `util/`, …), each with its own build script and only needed plugins, wired via `implementation(project(":..."))`.
