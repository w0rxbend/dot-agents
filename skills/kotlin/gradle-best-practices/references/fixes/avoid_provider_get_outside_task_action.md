# Do not call `get()` on a Provider outside a Task action (`avoid_provider_get_outside_task_action`)

**Rule:** Never query a provider during configuration; transform via `map`/`flatMap` so resolution happens at execution.

**Fix:** Removing `.get()` is only half the fix — check the receiving parameter's type (wrong types compile and pass builds while silently writing bogus values):

| Receiver type | Raw provider behavior |
|---|---|
| `Provider<T>` / `Property<T>` (`.set(…)`, `Directory.file(Provider)`, `from(…)`) | lazy and correct |
| `Object` / `String` / `Any` (`systemProperty`, `environment`, `args`, `extra[…]`, `"$p"`) | **stringified** via `toString()` (`extension '…' property '…'`) |

For `Object`/`String`/`Any` APIs, call `.get()` inside a task action (where it is permitted):
```kotlin
tasks.register<JavaExec>("runDemo") {
    doFirst { systemProperty("carlog.file", carLogExtension.logFileName.get()) }
}
```

**Don't:**
```kotlin
tasks.register<MyTask>("bad") {
    myInput = "env=${currentEnvironment.get()}"
    myOutput = layout.buildDirectory.get().asFile.resolve("out.txt")
}
```

**Do:**
```kotlin
tasks.register<MyTask>("good") {
    myInput = currentEnvironment.map { "env=$it" }
    myOutput = layout.buildDirectory.file("out.txt")
}
```
