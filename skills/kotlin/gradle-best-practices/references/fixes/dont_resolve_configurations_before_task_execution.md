# Don't resolve Configurations before Task Execution (`dont_resolve_configurations_before_task_execution`)

**Rule:** Never resolve a configuration during configuration; wire it into an `@InputFiles ConfigurableFileCollection` so task dependencies survive.

**Don't:**
```kotlin
abstract class BadPrinter : DefaultTask() {
    @get:InputFiles var classpath: Set<File> = emptySet()
}
tasks.register<BadPrinter>("bad") {
    classpath = configurations.named("runtimeClasspath").get().resolve()
}
```

**Do:**
```kotlin
abstract class GoodPrinter : DefaultTask() {
    @get:InputFiles abstract val classpath: ConfigurableFileCollection
}
tasks.register<GoodPrinter>("good") {
    classpath.from(configurations.named("runtimeClasspath"))
}
```
