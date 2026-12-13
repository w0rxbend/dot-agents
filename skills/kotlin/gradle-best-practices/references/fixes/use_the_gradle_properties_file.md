# Set Build Flags in `gradle.properties` (`use_the_gradle_properties_file`)

**Rule:** Commit Gradle build flags in root `gradle.properties` instead of passing them per CLI invocation.

**Don't:**
```sh
./gradlew build --continue --parallel
```

**Do:**
```properties
# root gradle.properties
org.gradle.continue=true
org.gradle.parallel=true
```
