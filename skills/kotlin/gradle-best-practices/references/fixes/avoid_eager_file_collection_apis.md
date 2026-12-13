# Avoid using eager APIs on File Collections (`avoid_eager_file_collection_apis`)

**Rule:** Do not call methods (`.files`, `.isEmpty()`, `.size`, `.asPath`, `.toList()`) that resolve a `FileCollection`/`Configuration` during configuration.

**Fix:** Pass the collection unresolved (`countMe.from(configurations.runtimeClasspath)`) and inspect inside `@TaskAction`.

**Don't:**
```kotlin
tasks.register<FileCounterTask>("bad") {
    if (!configurations.runtimeClasspath.get().isEmpty()) {
        countMe.from(configurations.runtimeClasspath.get().files)
    }
}
```

**Do:**
```kotlin
abstract class FileCounterTask : DefaultTask() {
    @get:InputFiles abstract val countMe: ConfigurableFileCollection
    @TaskAction fun count() { logger.lifecycle("Count: ${countMe.files.size}") }
}
tasks.register<FileCounterTask>("good") {
    countMe.from(configurations.runtimeClasspath)
}
```
