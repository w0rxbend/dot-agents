# Use Content Filtering with multiple Repositories (`use_content_filtering`)

**Rule:** With multiple repositories, declare `content {}` or `exclusiveContent {}` filters so each coordinate resolves deterministically from its intended repository.

**Don't:**
```kotlin
dependencyResolutionManagement {
    repositories { mavenCentral(); google() }
}
```

**Do:**
```kotlin
dependencyResolutionManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("androidx.*")
                includeGroup("com.google.gms")
            }
        }
        mavenCentral() // fallback last
    }
}
```
(Or `exclusiveContent { forRepository { google() }; filter { includeGroupByRegex("androidx.*") } }`.)
