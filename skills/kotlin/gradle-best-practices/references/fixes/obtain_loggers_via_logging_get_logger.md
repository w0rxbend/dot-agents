# Obtain Loggers via `Logging.getLogger(Class)` outside of Tasks (`obtain_loggers_via_logging_get_logger`)

**Rule:** Name non-task loggers after their owning class. `project.logger` is shared under `org.gradle.api.Project` (untraceable, breaks config cache in tasks, unavailable in `Plugin` constructors and `BuildService`). `Task.getLogger()` / inherited task `logger` is the exception — Gradle attributes it per task.

**Fix:** Declare `private val logger = Logging.getLogger(TheClass::class.java)` in a companion object. Never `@Inject` a `Logger` (not injectable; not serializable in `BuildServiceParameters`).

**Don't:**
```kotlin
abstract class GreetingService : BuildService<BuildServiceParameters.None> {
    @get:Inject abstract val logger: Logger // invalid
}
abstract class GreetingPlugin : Plugin<Project> {
    override fun apply(project: Project) { project.logger.lifecycle("Applying") }
}
```

**Do:**
```kotlin
abstract class GreetingPlugin : Plugin<Project> {
    companion object { private val logger = Logging.getLogger(GreetingPlugin::class.java) }
    override fun apply(project: Project) { logger.lifecycle("Applying") }
}
abstract class GreetingTask : DefaultTask() {
    @TaskAction fun run() { logger.lifecycle("OK") } // Task's own logger is fine
}
```
