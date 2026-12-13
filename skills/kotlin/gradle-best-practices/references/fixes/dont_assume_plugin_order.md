# Don't Assume your Plugin is Applied after Another (`dont_assume_plugin_order`)

**Rule:** Never depend on plugin application order.

**Fix:** Use `pluginManager.withPlugin("id") {}` for optional reactions, or `pluginManager.apply("id")` for required prerequisites. **An `if (hasPlugin)` check is NOT a guard:** `plugins.hasPlugin`, `pluginManager.hasPlugin`, and `plugins.findPlugin` are eager point-in-time checks that silently skip when this plugin is applied first.

**Don't:**
```kotlin
// Eager guard — silently skipped if applied first:
if (project.plugins.hasPlugin("java-library")) { configureJavaModule(project) }

// Direct extension lookup — fails if 'java' isn't applied yet:
project.extensions.getByType(JavaPluginExtension::class.java).toolchain {
    languageVersion.set(JavaLanguageVersion.of(21))
}
```

**Do:**
```kotlin
// Optional reaction — fires regardless of order:
project.pluginManager.withPlugin("java") {
    project.extensions.configure(JavaPluginExtension::class.java) {
        toolchain.languageVersion.set(JavaLanguageVersion.of(21))
    }
}

// Required prerequisite — apply explicitly:
project.pluginManager.apply("java")
project.extensions.configure(JavaPluginExtension::class.java) { /* ... */ }
```
