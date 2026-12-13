# Wire lazy task outputs using `map` and `flatMap` (`map_versus_flatmap`)

**Rule:** Use `flatMap` to reach a `Provider`-typed task output (preserving task dependencies) and `map` to transform its value; declare producer outputs as annotated abstract properties (`@OutputFile RegularFileProperty`).

**Don't:**
```kotlin
tasks.register<ConsumerTask>("bad") {
    inputContent.set(generatorTask.map { it.outputFile.get().asFile.readText() })
}
```

**Do:**
```kotlin
tasks.register<ConsumerTask>("good") {
    inputContent.set(generatorTask.flatMap { it.outputFile }.map { it.asFile.readText() })
}
```
