# `stability_config.conf` — Grammar & Examples

`stabilityConfigurationFiles` (Compose Compiler **1.5.5+**, plural `ListProperty`) points the compiler at plain-text files listing types to treat as stable without modifying unowned source. Companion to [stabilizing-compose-types](../SKILL.md).

**Contract warning:** The compiler does not validate listed types. Listing a mutable type causes silent missed recompositions (stale UI, no warning or crash).

## Gradle wire-up

```kotlin
// build.gradle.kts (module, subprojects { }, or convention plugin)
composeCompiler {
    stabilityConfigurationFiles.add(
        rootProject.layout.projectDirectory.file("stability_config.conf")
    )
}
```

- Calling `.add(...)` multiple times unions all files.
- **Legacy note:** singular `stabilityConfigurationFile = ...` is `@Deprecated`; use plural `stabilityConfigurationFiles.add(...)`.

## Grammar & resolution rules

```text
# Comments start with #. Blank lines allowed.
java.time.LocalDateTime        # 1. Exact FQCN
com.example.data.*             # 2. Direct children of one package segment
com.example.data.**            # 3. Package + all subpackages recursively
com.example.GenericClass<*,_>  # 4. Generic bitmask: * participates, _ ignored (left-to-right)
```

- **Exact beats wildcard** (`com.example.data.User` beats `com.example.data.*`).
- **Wildcards match packages only**, never type-name prefixes (`com.example.data.U*` is invalid).
- **`*`** = one segment (`com.example.*` does not match `com.example.sub.User`); **`**`** = recursive.
- **Generic bitmask is positional** and must match type-parameter count (`Pair<*,*>` not `Pair<*>`). Each `*` slot queries the substituted type's `$stable`.

## Worked examples

```text
# Immutable java.time subset (MUST NOT add mutable java.util.Date — use Instant)
java.time.Instant
java.time.LocalDate
java.time.LocalDateTime
java.time.LocalTime
java.time.OffsetDateTime
java.time.ZonedDateTime
java.time.Duration
java.time.Period
java.time.Year
java.time.YearMonth
java.time.MonthDay
java.time.ZoneId
java.time.ZoneOffset

# Audited internal data package (record audit date; pair with CI stability checks)
# Audited 2026-04: all data classes with val fields
com.example.data.**

# Generics with bitmask
dagger.Lazy<*>                 # stability depends on T (bit 0 = *)
com.example.cache.Cached<_,*>  # depends on VALUE only (bit 1 = *)
com.example.token.Opaque<_>    # always stable regardless of T (bitmask 0b0)
```

**`kotlin.collections` opt-in (use with caution):**

```text
# Strong opt-in: every producer MUST NOT pass an aliased MutableList/Set/Map.
kotlin.collections.List
kotlin.collections.Set
kotlin.collections.Map
```

**Preferred:** use `kotlinx.collections.immutable` (`ImmutableList`/`Set`/`Map`) so the type system enforces immutability instead of a fragile team contract.

## Caveats & checklist

- **Additive with annotations:** use annotations on owned source (keeps contract next to code) and config files on unowned/third-party types.
- **Silent misses:** mistyped FQCNs silently match nothing; copy FQCNs directly from `classes.txt`, prefer narrowest patterns (`java.time.LocalDateTime` over `java.**`), and comment every entry with date + rationale.
- **Re-run reports:** verify previously `unstable` params flip to `stable` in `composables.txt`.
- **Strong Skipping (Kotlin 2.0.20+):** unstable types fall back to `===`, so freshly allocated equal values (e.g., `LocalDateTime`) still force recomposition without config; whitelisting restores `equals`-based skipping.
- **CI gating:** pair config files with CI stability regression checks (`skydoves/compose-stability-analyzer` `./gradlew :app:stabilityCheck` or `ComposeGuard`) and share the config across modules via a convention plugin.

## See also

- Android Developers — Fix stability: https://developer.android.com/develop/ui/compose/performance/stability/fix
- skydoves/compose-stability-inference: https://github.com/skydoves/compose-stability-inference
- skydoves/compose-stability-analyzer: https://github.com/skydoves/compose-stability-analyzer
