# Don't Explicitly Depend on the Kotlin Standard Library (`dont_depend_on_kotlin_stdlib`)

**Rule:** Omit explicit `kotlin-stdlib` dependencies — the Kotlin Gradle Plugin adds the matching version automatically.

**Don't:**
```kotlin
plugins { kotlin("jvm").version("2.4.0") }
dependencies { api(kotlin("stdlib")) }
```

**Do:**
```kotlin
plugins { kotlin("jvm").version("2.4.0") }
```
