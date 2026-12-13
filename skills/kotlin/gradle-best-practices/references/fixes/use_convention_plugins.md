# Use Convention Plugins for Common Build Logic (`use_convention_plugins`)

**Rule:** Extract duplicated build configuration into reusable convention plugins.

**Fix (structural):** Create small, composable precompiled script plugins in `build-logic/src/main/kotlin/` (e.g. `my.java-library.gradle.kts`) and apply via `plugins { id("my.java-library") }`.
