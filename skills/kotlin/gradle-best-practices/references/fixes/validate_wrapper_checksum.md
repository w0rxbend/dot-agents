# Validate the Gradle Wrapper on every Upgrade (`validate_wrapper_checksum`)

**Rule:** Verify the committed `gradle/wrapper/gradle-wrapper.jar` (an executable binary run on every `./gradlew`) matches the official Gradle release artifact. Distinct from `validate_gradle_checksum` (which verifies the downloaded distribution).

**Fix:** Regenerate with a trusted Gradle install at the **exact version in `distributionUrl`** and diff against the committed jar (genuine jars are byte-identical; report any diff instead of silently overwriting):
```sh
gradle wrapper --gradle-version <version-in-distributionUrl>
git diff --stat gradle/wrapper/gradle-wrapper.jar
```
