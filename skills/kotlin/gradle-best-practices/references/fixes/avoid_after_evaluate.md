# Avoid `afterEvaluate` (`avoid_after_evaluate`)

**Rule:** Never use `project.afterEvaluate {}` to configure tasks, wire properties, or react to plugins.

**Fix:** Wire lazily via `Property<T>` / `Provider<T>` and react to plugins with `pluginManager.withPlugin("id") {}`.

**Don't:**
```kotlin
afterEvaluate { the<AppInfoExtension>().appName.set("my-app") }
```

**Do:**
```kotlin
appInfo { appName.set("my-app") }
```
