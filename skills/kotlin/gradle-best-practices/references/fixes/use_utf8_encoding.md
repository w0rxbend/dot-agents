# Use UTF-8 File Encoding (`use_utf8_encoding`)

**Rule:** Pin UTF-8 file encoding for cross-platform consistency and cacheability.

**Fix:** Append `-Dfile.encoding=UTF-8` to `org.gradle.jvmargs` in root `gradle.properties` (preserve existing JVM flags):
```properties
org.gradle.jvmargs=-Dfile.encoding=UTF-8
```
