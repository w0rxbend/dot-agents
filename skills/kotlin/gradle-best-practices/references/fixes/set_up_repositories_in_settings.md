# Set up your Dependency Repositories in the Settings file (`set_up_repositories_in_settings`)

**Rule:** Declare repositories centrally in `settings.gradle(.kts)` under `pluginManagement` and `dependencyResolutionManagement`, not in build scripts.

**Fix:** Move repositories to settings and add `RepositoriesMode.FAIL_ON_PROJECT_REPOS` once project-level `repositories {}` blocks are removed.

**Don't:**
```kotlin
// build.gradle.kts
buildscript { repositories { gradlePluginPortal() } }
repositories { mavenCentral() }
```

**Do:**
```kotlin
// settings.gradle.kts
pluginManagement { repositories { gradlePluginPortal(); mavenCentral() } }
dependencyResolutionManagement {
    repositoriesMode = RepositoriesMode.FAIL_ON_PROJECT_REPOS
    repositories { mavenCentral() }
}
```
