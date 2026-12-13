# Avoid Expensive Computations in Configuration Phase (`avoid_computations_in_configuration_phase`)

**Rule:** Move file I/O, network calls, and CPU-heavy work out of configuration into `@TaskAction` (or a lazily-queried `Provider`) with declared inputs/outputs.

**Don't:**
```kotlin
abstract class MyTask : DefaultTask() {
    @get:Input lateinit var result: String
    @TaskAction fun run() { logger.lifecycle(result) }
}
tasks.register<MyTask>("myTask") { result = heavyWork() }
```

**Do:**
```kotlin
abstract class MyTask : DefaultTask() {
    @TaskAction fun run() { logger.lifecycle(heavyWork()) }
}
tasks.register<MyTask>("myTask")
```
