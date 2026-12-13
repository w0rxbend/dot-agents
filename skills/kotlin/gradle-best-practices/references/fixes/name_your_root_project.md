# Name Your Root Project (`name_your_root_project`)

**Rule:** Always set `rootProject.name` in settings so the project name does not depend on the checkout directory.

**Fix:** Add `rootProject.name = "my-project"` (or `'my-project'` in Groovy) **after** any `pluginManagement {}` or `plugins {}` block (Gradle rejects statements before `plugins {}`).

**Don't:**
```kotlin
// settings.gradle.kts with no rootProject.name
```

**Do:**
```kotlin
rootProject.name = "my-example-project"
```
