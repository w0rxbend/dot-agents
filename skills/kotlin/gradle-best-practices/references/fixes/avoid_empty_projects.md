# Avoid Unintentionally Creating Empty Projects (`avoid_empty_projects`)

**Rule:** With nested directory layouts, use a flat include name + explicit `projectDir` so Gradle does not synthesize empty intermediate projects.

**Don't:**
```kotlin
include(":app")
include(":subs:web:my-web-module")
```

**Do:**
```kotlin
include(":app")
include(":my-web-module")
project(":my-web-module").projectDir = file("subs/web/my-web-module")
```
(Invocation becomes `gradle :my-web-module:build`.)
