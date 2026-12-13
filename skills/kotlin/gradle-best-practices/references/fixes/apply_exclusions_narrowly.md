# Apply Exclusions Narrowly (`apply_exclusions_narrowly`)

**Rule:** Attach exclusions to the specific dependency dragging in the module, naming both `group` and `module` — never the whole group or configuration.

**Don't:**
```kotlin
dependencies { implementation("org.hibernate:hibernate-core:3.6.10.Final") }
configurations { "implementation" { exclude(group = "cglib") } }
```

**Do:**
```kotlin
dependencies {
    implementation("org.hibernate:hibernate-core:3.6.10.Final") {
        exclude(group = "cglib", module = "cglib")
    }
}
```
