# Don't access a `Project` instance during Task Execution (`dont_access_project_instance_inside_task`)

**Rule:** Never touch `Project` inside `@TaskAction`/`doLast`/`doFirst`; capture values as `@Input` properties during configuration (required for configuration cache).

**Don't:**
```kotlin
abstract class VersionTask : DefaultTask() {
    @get:OutputDirectory abstract val outputDirectory: DirectoryProperty
    @TaskAction fun run() {
        outputDirectory.file("version.txt").get().asFile.writeText(project.version.toString())
    }
}
```

**Do:**
```kotlin
abstract class VersionTask : DefaultTask() {
    @get:Input abstract val version: Property<String>
    @get:OutputDirectory abstract val outputDirectory: DirectoryProperty
    @TaskAction fun run() {
        outputDirectory.file("version.txt").get().asFile.writeText(version.get())
    }
}
tasks.register<VersionTask>("generateVersionFile") {
    version.set(project.version.toString())
    outputDirectory.set(layout.buildDirectory)
}
```
