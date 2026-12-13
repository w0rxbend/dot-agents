# Always Declare Attributes on Consumable and Resolvable Configurations (`use_attributes_on_configurations`)

**Rule:** Every custom consumable or resolvable configuration must declare matching attributes for variant-aware resolution (never target by explicit `configuration = "..."`).

**Don't:**
```kotlin
// producer
configurations.consumable("customElements")
artifacts { add("customElements", generateFile) }

// consumer
dependencies { customElementsDependencies(project(path = ":producer", configuration = "customElements")) }
val customElements = configurations.resolvable("customElements") { extendsFrom(customElementsDependencies.get()) }
```

**Do:**
```kotlin
// producer
val CUSTOM_ATTR = Attribute.of("custom", String::class.java)
dependencies.attributesSchema.attribute(CUSTOM_ATTR)
configurations.consumable("customElements") {
    attributes {
        attribute(Category.CATEGORY_ATTRIBUTE, objects.named(Category.LIBRARY))
        attribute(CUSTOM_ATTR, "my-custom-value")
    }
    outgoing { artifact(generateFile) }
}

// consumer
val CUSTOM_ATTR = Attribute.of("custom", String::class.java)
dependencies.attributesSchema.attribute(CUSTOM_ATTR)
dependencies { customElementsDependencies(project(":producer")) }
val customElements = configurations.resolvable("customElements") {
    extendsFrom(customElementsDependencies.get())
    attributes {
        attribute(Category.CATEGORY_ATTRIBUTE, objects.named(Category.LIBRARY))
        attribute(CUSTOM_ATTR, "my-custom-value")
    }
}
```
