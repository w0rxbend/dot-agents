# Testing

Read only if project defines a custom task type or plugin (else *not applicable*).

## Test your custom Task and Plugins with TestKit · `test_custom_types_with_testkit` · Medium
When: custom task class or plugin in `buildSrc/`, `build-logic/`, or inline.
Detect (det): `: DefaultTask()`, `extends DefaultTask`, `: Plugin<Project>`, or `implements Plugin<Project>` with no `gradleTestKit()` and no `GradleRunner`.
Fix: Move to `build-logic/` and add a TestKit functional test suite. Structural.
