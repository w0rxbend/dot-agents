# Use unique output files and directories (`use_unique_output_files_and_directories`)

**Rule:** Give every task its own distinct output path (or distinct `@OutputFile` names) so sibling tasks do not invalidate each other.

**Don't:**
```kotlin
tasks.register<GreetingTask>("greeterA") { outputDirectory = layout.buildDirectory.dir("greetings") }
tasks.register<GreetingTask>("greeterB") { outputDirectory = layout.buildDirectory.dir("greetings") }
```

**Do:**
```kotlin
tasks.register<GreetingTask>("greeterA") { outputDirectory = layout.buildDirectory.dir("greetings") }
tasks.register<GreetingTask>("greeterB") { outputDirectory = layout.buildDirectory.dir("greetings-2") }
```
