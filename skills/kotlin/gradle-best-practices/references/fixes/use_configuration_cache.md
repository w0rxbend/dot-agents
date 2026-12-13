# Use the Configuration Cache (`use_configuration_cache`)

**Rule:** Enable the configuration cache so Gradle reuses the serialized task graph across runs.

**Fix:** Add `org.gradle.configuration-cache=true` to root `gradle.properties`, then run the build. If incompatibilities surface (commonly `afterEvaluate`, `Project` in task actions, or eager resolution), report them rather than silently reverting the flag.

**Don't:**
```properties
# org.gradle.configuration-cache=false (or omitted)
```

**Do:**
```properties
org.gradle.configuration-cache=true
```
