# Group and Describe custom Tasks (`group_describe_tasks`)

**Rule:** Set `group` and `description` on every custom task (in registration or constructor) so it appears in `tasks` output.

**Don't:**
```kotlin
tasks.register("generateDocs") { /* ... */ }
```

**Do:**
```kotlin
tasks.register("generateDocs") {
    group = "documentation"
    description = "Generates project documentation from source files."
}
```
