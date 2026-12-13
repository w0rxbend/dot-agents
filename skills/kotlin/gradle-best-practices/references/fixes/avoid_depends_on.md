# Avoid DependsOn (`avoid_depends_on`)

**Rule:** Use `dependsOn` only for lifecycle tasks with no actions. Between working tasks, wire inputs/outputs so Gradle infers ordering.

**Fix:** Branch on artifact flow:
- **Artifact flows:** wire producer output to consumer input (`inputs.file(tasks.named<Producer>("produce").map { it.outputFile })` or `from(tasks.named(...))`) and delete `dependsOn`.
- **Pure ordering (no artifact):** choose by guarantee:

| Follow-up must… | Use |
|---|---|
| always run as part of second task | fold shared logic into a helper called by both tasks (reuse, not duplication); drop edge |
| always trail producer when producer runs | `finalizedBy` on producer |
| only order when both are already scheduled | `mustRunAfter` |

Do not mark unfixable without evaluating the pure-ordering branches.

**Don't:**
```kotlin
tasks.register<SimpleTranslationTask>("translate") { dependsOn(tasks.named("helloWorld")) }
```

**Do:**
```kotlin
tasks.register<SimpleTranslationTask>("translate") {
    inputs.file(tasks.named<SimplePrintingTask>("helloWorld").map { it.messageFile })
}
```
