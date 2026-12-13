# Avoid Redundant Dependency Declarations (`avoid_duplicate_dependencies`)

**Rule:** Do not declare the same module twice or in two configurations where one implies the other.

**Fix:** Keep the single declaration with the widest correct scope (`api` over `implementation`) and delete duplicates.

**Don't:**
```kotlin
dependencies {
    api("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.0")
}
```

**Do:**
```kotlin
dependencies { api("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.0") }
```
