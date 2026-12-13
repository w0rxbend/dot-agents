# Use Version Catalogs to Centralize Dependency Versions (`use_version_catalogs`)

**Rule:** Centralize dependency/plugin versions in `gradle/libs.versions.toml` instead of build scripts or `ext`/`extra` properties.

**Accessor rule:** Gradle converts each `-` (and `_`) in a key into a **dot** (not camelCase): `commons-lang3` → `libs.commons.lang3` (`libs.commonsLang3` fails). CamelCase within a single segment stays as-is (`jackson-dataformatCsv` → `libs.jackson.dataformatCsv`).

**Safe rollout:** Write `gradle/libs.versions.toml`, update all reference sites in one step, and build immediately — any mismatched accessor fails configuration with its exact name.

**Don't:**
```kotlin
plugins { id("com.github.ben-manes.versions").version("0.45.0") }
val groovyVersion = "3.0.5"
dependencies {
    api("org.codehaus.groovy:groovy:$groovyVersion")
    testImplementation("org.junit.jupiter:junit-jupiter:5.10.0")
}
```

**Do:**
```toml
# gradle/libs.versions.toml
[versions]
groovy = "3.0.5"
junit-jupiter = "5.10.0"
[libraries]
groovy-core = { module = "org.codehaus.groovy:groovy", version.ref = "groovy" }
commons-lang3 = { group = "org.apache.commons", name = "commons-lang3", version = { strictly = "[3.8, 4.0[", prefer = "3.9" } }
junit-jupiter = { module = "org.junit.jupiter:junit-jupiter", version.ref = "junit-jupiter" }
[bundles]
groovy = ["groovy-core"]
[plugins]
versions = { id = "com.github.ben-manes.versions", version = "0.45.0" }
```
```kotlin
// build.gradle.kts
plugins { alias(libs.plugins.versions) }
dependencies {
    api(libs.bundles.groovy)
    implementation(libs.commons.lang3)
    testImplementation(libs.junit.jupiter)
}
```
