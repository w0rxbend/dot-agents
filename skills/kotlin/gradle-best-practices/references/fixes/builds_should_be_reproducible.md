# Build Output Should Be Byte-for-Byte Reproducible (`builds_should_be_reproducible`)

**Rule:** Identical sources must produce byte-identical archives across machines and time.

**Fix:** Remove overrides of Gradle 9 defaults (`preserveFileTimestamps = false`, `reproducibleFileOrder = true`) and pin the JDK toolchain (verify the build succeeds with the pinned version).

**Don't:**
```kotlin
tasks.named<Jar>("jar") {
    isPreserveFileTimestamps = true
    isReproducibleFileOrder = false
}
```

**Do:**
```kotlin
java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }
```
