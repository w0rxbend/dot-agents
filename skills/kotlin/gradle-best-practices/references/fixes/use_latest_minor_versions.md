# Use the Latest Minor Version of Gradle (`use_latest_minor_versions`)

**Rule:** Stay on the latest minor release of the project's current major Gradle line, and keep plugins updated.

**Fix:** Target the latest minor of the current major (crossing a major is separate; being on 8.x alone is not a violation). Delegate the upgrade to the **`gradle-wrapper-upgrade`** skill (never hand-edit `gradle-wrapper.properties`), then update plugins (Gradle before plugins).
