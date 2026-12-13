# Test your custom Task and Plugins with TestKit (`test_custom_types_with_testkit`)

**Rule:** Verify custom tasks and plugins with Gradle TestKit.

**Fix (structural):**
1. Move custom types out of build scripts into `build-logic/` (report alongside `favor_composite_builds`).
2. Add a `JvmTestSuite` with `implementation(gradleTestKit())`:
```kotlin
val functionalTest = testing.suites.register("functionalTest", JvmTestSuite::class) {
    useJUnitJupiter()
    dependencies { implementation(gradleTestKit()) }
}
```
3. Register with `gradlePlugin { testSourceSets(functionalTest.get().sources) }`.
4. Test registration/configuration, execution/outputs, determinism, and `--build-cache` cacheability.
5. Wire into lifecycle: `tasks.named("check") { dependsOn(functionalTest) }`.
