# Do Not Use Internal APIs (`do_not_use_internal_apis`)

**Rule:** Never use packages containing `.internal.` or types ending in `Internal`/`Impl`.

**Fix:** Replace with a public API; if none exists, copy the needed logic into the project.

**Don't:**
```kotlin
import org.gradle.api.internal.attributes.AttributeContainerInternal
val map = (attributes as AttributeContainerInternal).asMap()
```

**Do:**
```kotlin
val map = attributes.keySet().associate {
    Attribute.of(it.name, it.type) to attributes.getAttribute(it)
}
```
