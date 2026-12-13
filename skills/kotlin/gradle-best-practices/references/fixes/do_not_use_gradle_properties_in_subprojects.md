# Do not use `gradle.properties` in subprojects (`do_not_use_gradle_properties_in_subprojects`)

**Rule:** Do not place `gradle.properties` inside subprojects; properties there behave inconsistently.

**Fix:** Move values to root `gradle.properties` and **delete** the subproject's file outright (truncating it to empty leaves the violation). For per-subproject settings, use a convention plugin with an extension.

**Don't:**
```kotlin
// app/build.gradle.kts (relying on app/gradle.properties)
tasks.register("printProperties") {
    val propA = project.findProperty("propertyA")
    doLast { println(propA) }
}
```

**Do:**
```kotlin
// app/build.gradle.kts (with convention plugin)
plugins { id("project-properties") }
myProperties {
    propertyA = providers.gradleProperty("propertyA")
    propertyB = "otherValue"
}
```
