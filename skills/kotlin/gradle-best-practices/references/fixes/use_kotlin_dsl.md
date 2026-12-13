# Use Kotlin DSL (`use_kotlin_dsl`)

**Rule:** Prefer Kotlin DSL (`.gradle.kts`) over Groovy DSL for type safety and IDE support.

**Fix (structural — plan & confirm first):** Migrate incrementally, one script at a time, verifying the build stays green after each script.
