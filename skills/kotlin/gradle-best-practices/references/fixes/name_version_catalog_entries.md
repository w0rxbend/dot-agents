# Name Version Catalog Entries Appropriately (`name_version_catalog_entries`)

**Rule:** Name catalog entries from module coordinates: 1–3 dash-separated segments, drop the TLD, convert artifact dashes to camelCase, avoid redundant segments.

**Fix:** Rename keys per the mapping below (Gradle turns `-` into `.` in the `libs.` accessor; camelCase inside a segment stays as-is). Update every accessor reference and re-run the build.

| Coordinates | Catalog key | Accessor |
|---|---|---|
| `org.apache.commons:commons-lang3` | `commons-lang3` | `libs.commons.lang3` |
| `com.fasterxml.jackson.core:jackson-databind` | `jackson-databind` | `libs.jackson.databind` |
| `com.fasterxml.jackson.dataformat:jackson-dataformat-csv` | `jackson-dataformatCsv` | `libs.jackson.dataformatCsv` |
| `org.slf4j:slf4j-api` | `slf4j-api` | `libs.slf4j.api` |
| `org.spockframework:spock-core` | `spock-core` | `libs.spock.core` |
| `org.junit.platform:junit-platform-launcher` | `junit-platform-launcher` | `libs.junit.platform.launcher` |
