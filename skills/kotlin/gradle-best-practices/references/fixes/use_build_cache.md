# Use the Build Cache (`use_build_cache`)

**Rule:** Enable the build cache to reuse task outputs when inputs are unchanged.

**Don't:**
```properties
# org.gradle.caching=false (or omitted)
```

**Do:**
```properties
org.gradle.caching=true
```
