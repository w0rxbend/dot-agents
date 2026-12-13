# Don't hardcode Task names unless they are documented as Public API (`dont_hardcode_task_names`)

**Rule:** Prefer in order: (1) plugin DSL extension (`java {}`, `publishing {}`), (2) task type (`tasks.withType<T>()`), (3) task name **only** via documented public API constants.

**Don't:**
```kotlin
tasks.named<JavaCompile>("compileJava").configure {
    sourceCompatibility = "17"
    targetCompatibility = "17"
}
```

**Do:**
```kotlin
tasks.named<JavaCompile>(JavaPlugin.COMPILE_JAVA_TASK_NAME) {
    sourceCompatibility = "17"
    targetCompatibility = "17"
}
```
