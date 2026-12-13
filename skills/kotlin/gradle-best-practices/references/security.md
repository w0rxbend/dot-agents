# Security

## Validate the Gradle Distribution SHA-256 Checksum · `validate_gradle_checksum` · High
When: `gradle/wrapper/gradle-wrapper.properties` exists.
Detect (det): missing `distributionSha256Sum`.
Fix: Add published `distributionSha256Sum` for the exact `distributionUrl` artifact.

## Validate the Gradle Wrapper on every Upgrade · `validate_wrapper_checksum` · Medium
When: `gradle/wrapper/gradle-wrapper.jar` is committed (separate from `validate_gradle_checksum`; report both if applicable).
Detect (det): jar present. Offline check cannot verify genuineness against Gradle's published SHA-256 — report as standing advice, never as a clean bill of health.
Fix: Regenerate with a trusted Gradle install at the same version and diff against committed jar (must be byte-identical).

## Do not Run `./gradlew` on Untrusted Projects · `run_gradle_on_external_projects` · Recommendation
When: operator guidance — do **not** report unless suspicious constructs exist (`exec`/`ProcessBuilder`, obfuscated strings, non-Gradle `distributionUrl`), then report *that* construct with this anchor.
Detect (heur): `exec(`, `ProcessBuilder`, `Runtime.getRuntime().exec`, base64-like literals, unexpected download hosts.
Fix: Report the construct and what it does; never remove silently.

## Build Output Should Be Byte-for-Byte Reproducible · `builds_should_be_reproducible` · Medium
When: produces archives (`jar`, `war`, `zip`, `AbstractArchiveTask`).
Detect (det): `(is)PreserveFileTimestamps = true`, `(is)ReproducibleFileOrder = false`, or missing `java { toolchain { languageVersion = ... } }`.
Fix: Remove overrides of Gradle 9 defaults and pin JDK via toolchain.

## Build your Published Artifacts Securely · `build-published-artifacts-securely` · Medium
When: publishes (`maven-publish`, `publishing {}`, `signing`). Raise with prerequisite `builds_should_be_reproducible`.
Detect (det): advisory only (do not inspect CI configs or name CI products). Report once as standing advice when publishing — never violation or pass.
Fix: Publish from a fresh, isolated, ephemeral machine with build cache and prior outputs disabled.
