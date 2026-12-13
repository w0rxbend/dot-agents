# Validate the Gradle Distribution SHA-256 Checksum (`validate_gradle_checksum`)

**Rule:** Pin `distributionSha256Sum` in `gradle/wrapper/gradle-wrapper.properties` so Gradle verifies the downloaded distribution.

**Fix:** Set the published checksum matching the exact version and `-bin`/`-all` variant in `distributionUrl` (never invent or carry over an old checksum; report the exact needed value if unavailable offline):
```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-9.5.0-bin.zip
distributionSha256Sum=<sha256 from gradle.org/release-checksums>
```
