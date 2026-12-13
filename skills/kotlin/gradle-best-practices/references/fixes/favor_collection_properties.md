# Favor collection property types over a `Property` holding a collection (`favor_collection_properties`)

**Rule:** `Property<Collection<T>>` replaces values wholesale and forces eager `.get()` to append. `ListProperty<T>`, `SetProperty<T>`, and `MapProperty<K, V>` allow additive contributions (`add`/`addAll`/`put`) with per-element lazy providers and task dependencies. (Gradle rejects `Property<List<T>>`, so avoid `Property<Collection/Iterable>` and plain `List`/`Set`/`Map` inputs.)

**Don't:**
```kotlin
abstract class Report : DefaultTask() {
    @get:Input abstract val messages: Property<Collection<String>>
}
report.configure {
    messages = messages.get() + "Built with Gradle"      // eager read
    messages = writeVersion.flatMap { it.versionFile }   // overwrites above
        .map { listOf("Version: ${it.asFile.readText()}") }
}
```

**Do:**
```kotlin
abstract class Report : DefaultTask() {
    @get:Input abstract val messages: ListProperty<String>
}
report.configure {
    messages.add("Built with Gradle")
    messages.add(writeVersion.flatMap { it.versionFile }
        .map { "Version: ${it.asFile.readText()}" })     // carries task dep
}
```
