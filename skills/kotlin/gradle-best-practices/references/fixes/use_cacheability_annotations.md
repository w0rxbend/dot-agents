# Favor `@CacheableTask` and `@DisableCachingByDefault` over `cacheIf(Spec)` and `doNotCacheIf(String, Spec)` (`use_cacheability_annotations`)

**Rule:** Declare cacheability on the task class (`@CacheableTask` or `@DisableCachingByDefault(because = "...")`), not per instance via `outputs.cacheIf`/`doNotCacheIf`.

**Don't:**
```kotlin
abstract class CalculatorTask : DefaultTask() { /* ... */ }
tasks.register<CalculatorTask>("add1") { outputs.cacheIf { true } }
```

**Do:**
```kotlin
@CacheableTask
abstract class CalculatorTask : DefaultTask() { /* ... */ }
tasks.register<CalculatorTask>("add1")
```
