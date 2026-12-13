# Declare Dependencies using a single GAV (group:artifact:version) String (`single-gav-string`)

**Rule:** Use `"group:artifact:version"` strings; the named-argument map form is deprecated. Keep any `exclude`/`because` in a trailing block.

**Don't:**
```kotlin
dependencies {
    implementation(group = "com.fasterxml.jackson.core", name = "jackson-databind", version = "2.17.0")
    api(group = "com.google.guava", name = "guava", version = "32.1.2-jre") {
        exclude(group = "com.google.code.findbugs", module = "jsr305")
    }
}
```

**Do:**
```kotlin
dependencies {
    implementation("com.fasterxml.jackson.core:jackson-databind:2.17.0")
    api("com.google.guava:guava:32.1.2-jre") {
        exclude(group = "com.google.code.findbugs", module = "jsr305")
    }
}
```
