# Use `@PathSensitivity.NONE` for file inputs and `@PathSensitivity.RELATIVE` for directories (`default_path_sensitivities`)

**Rule:** Annotate file inputs `@PathSensitive(NONE)` and directory inputs `@PathSensitive(RELATIVE)` so absolute paths do not defeat up-to-date checks and caching.

**Don't:**
```kotlin
@get:InputFile
@get:PathSensitive(PathSensitivity.ABSOLUTE) // or omitted (defaults to ABSOLUTE)
abstract val candidatesFile: RegularFileProperty
```

**Do:**
```kotlin
@get:InputFile
@get:PathSensitive(PathSensitivity.NONE)
abstract val candidatesFile: RegularFileProperty
```
