# Prefer the `-bin` Gradle Distribution (`prefer_bin_distribution`)

**Rule:** Prefer the smaller `-bin` distribution over `-all` (which bundles sources and docs).

**Fix:** Re-run `:wrapper` at the **current** version with `--distribution-type=bin` and the matching `-bin` checksum (never hand-edit `gradle-wrapper.properties`, which gets overwritten):

```sh
./gradlew wrapper --gradle-version <current> --distribution-type=bin --gradle-distribution-sha256-sum <bin-sha256>
```

One run suffices when the version does not change (version changes belong to `gradle-wrapper-upgrade`). Always re-pin `distributionSha256Sum` for `-bin` or Gradle fails with `Verification of Gradle distribution failed!`.

**Don't:**
```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-<version>-all.zip
```

**Do:**
```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-<version>-bin.zip
```
