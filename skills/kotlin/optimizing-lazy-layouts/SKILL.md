---
name: optimizing-lazy-layouts
description: Use this skill to fix scroll jank, lost item state, and broken animateItem() animations in LazyColumn, LazyRow, LazyVerticalGrid, and LazyHorizontalGrid. Covers stable item keys, contentType for mixed-type feeds, Modifier.animateItem() requirements, hoisting allocation-heavy objects out of items lambdas, and validating item composable stability. Trigger on LazyColumn jank, dropped frames while scrolling, items losing state on insert/remove/reorder, sluggish mixed feeds (cards/headers/ads), animateItem() not animating, RecyclerView view-type analog, key parameter, or contentType parameter.
license: Apache-2.0. See LICENSE for complete terms.
metadata:
  author: Jaewoong Eum (skydoves)
  keywords:
  - jetpack-compose
  - performance
  - lazy-column
  - lazy-row
  - lazy-grid
  - scroll-jank
  - item-key
  - content-type
  - animate-item
---

# Optimizing Lazy Layouts — Keys, `contentType`, and `animateItem()`

Lazy layouts compose only visible items, but scroll performance degrades when items cannot be reused (missing/unstable `key`, missing `contentType`), when allocations happen inside `items { }`, or when item composables accept unstable parameters.

## When to use / When NOT to use

- **Use** for scroll jank/dropped frames on `LazyColumn`/`LazyRow`/`LazyVerticalGrid`/`LazyHorizontalGrid`, items losing scroll/focus/composition state on insert/remove/reorder, sluggish mixed-type feeds, non-working `Modifier.animateItem()`, or item composables recomposing per scroll tick.
- **Use another skill / approach** when:
  - Item composables take unstable parameters (`List<T>`, `Flow<T>`, `var`) → inspect compiler reports and fix with [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md) first (unstable params cancel all `key`/`contentType` gains).
  - An animation inside an item reads `state.value` in Composition → [deferring-state-reads](../deferring-state-reads/SKILL.md).
  - Scroll position drives a rare boolean (`firstVisibleItemIndex == 0`) → [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md).
  - High-velocity scroll still drops frames after item-level fixes → tune prefetch windows (`LazyLayoutCacheWindow` in Foundation 1.9+, pausable prefetch default in Foundation 1.10+, `NestedPrefetchScope`).

## Prerequisites

- Compose Foundation **1.7+** for GA `Modifier.animateItem()` (replaces experimental `animateItemPlacement`).
- Kotlin **2.0.0+** (`org.jetbrains.kotlin.plugin.compose`, Strong Skipping enabled by default).
- Measure on a **release + R8 build on a real physical device** (debug builds run interpreted/Live Literals and lie).

## Workflow

1. **Add stable `key` (`key = { it.id }`)** on every domain-backed `items(...)` / `itemsIndexed(...)` / grid call — **never** list index, `UUID.randomUUID()`, or mutable `hashCode()`.
2. **Add `contentType` (`it::class` or sealed enum)** for heterogeneous feeds (RecyclerView view-type analog so recycled slots reuse matching compositions); optional for homogeneous lists.
3. **Check item stability** in `composables.txt` (`restartable skippable`); fix unstable params via [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md).
4. **Hoist allocations out of `items { }`:** lift `painterResource(...)`, `BorderStroke`, shapes, and theme colors above `LazyColumn` (Compose deduplicates `Modifier` chains structurally — hoist `Modifier` only if profiling proves it matters).
5. **Pair `Modifier.animateItem()` with stable `key`** (silently no-ops without `key`; keep default specs unless custom `fadeInSpec`/`fadeOutSpec`/`placementSpec` are needed).
6. **Never wrap `items` content in `Row`/`Column`/`Box`** hoping to force skippability (inline composables are not restartable/skippable).
7. **Verify** on a release + R8 real device with Layout Inspector (counts plateau) and `@TraceRecomposition`.

## Patterns

### Missing or unstable `key`, and `animateItem()` without `key`

```kotlin
// WRONG: index-based identity loses state & breaks animateItem()
items(snacks) { snack -> SnackRow(snack, Modifier.animateItem()) }

// WRONG: fresh UUID discards cache every recomposition; mutable hashCode breaks identity
items(snacks, key = { UUID.randomUUID() }) { snack -> SnackRow(snack) }
items(snacks, key = { it.hashCode() }) { snack -> SnackRow(snack) }

// RIGHT: stable domain ID + contentType + animateItem()
LazyColumn {
    items(items = snacks, key = { it.id }, contentType = { it::class }) { snack ->
        SnackRow(snack, Modifier.animateItem())
    }
}
```

### Mixed feeds & grids → always pass `contentType`

```kotlin
// WRONG: without contentType, scrolling across Card/Ad/Header discards cached compositions
items(feed, key = { it.id }) { item -> /* when (item) ... */ }

// RIGHT: works identically for LazyColumn and LazyVerticalGrid (with optional span)
LazyVerticalGrid(columns = GridCells.Fixed(2)) {
    items(
        items = feed,
        key = { it.id },
        contentType = { it::class },
        span = { if (it is FeedItem.Header) GridItemSpan(maxLineSpan) else GridItemSpan(1) },
    ) { item ->
        when (item) {
            is FeedItem.Header -> HeaderRow(item, Modifier.animateItem())
            is FeedItem.Card -> CardCell(item, Modifier.animateItem())
        }
    }
}
```

### Allocations inside `items { }` → hoist above the lazy layout

```kotlin
// WRONG: resolves painter and allocates BorderStroke on every item composition
items(snacks, key = { it.id }) { snack ->
    val placeholder = painterResource(R.drawable.snack_placeholder)
    val border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline)
    Card(border = border) { AsyncImage(snack.imageUrl, placeholder = placeholder) }
}

// RIGHT: resolve once at parent
@Composable
fun SnackList(snacks: ImmutableList<Snack>) {
    val placeholder = painterResource(R.drawable.snack_placeholder)
    val border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline)
    LazyColumn {
        items(snacks, key = { it.id }, contentType = { it::class }) { snack ->
            Card(border = border) { AsyncImage(snack.imageUrl, placeholder = placeholder) }
        }
    }
}
```

### Unstable item composable cancels all lazy gains

```kotlin
// WRONG: List<String> is unstable → row recomposes on every scroll snapshot tick
@Composable fun SnackRow(snack: Snack, tags: List<String>) { /* ... */ }

// RIGHT: stabilize item model (see stabilizing-compose-types)
@Immutable data class Snack(val id: Long, val name: String, val tags: ImmutableList<String>)
@Composable fun SnackRow(snack: Snack) { /* ... */ }
```

## Mandatory rules & Verification

- **MUST** supply a stable domain `key` (never index, `UUID.randomUUID()`, or mutable `hashCode()`), `contentType` for mixed lists/grids, and `restartable skippable` item composables ([stabilizing-compose-types](../stabilizing-compose-types/SKILL.md)).
- **MUST NOT** call `Modifier.animateItem()` without `key`, or wrap `items` in `Row`/`Column`/`Box` to force skippability.
- **PREFERRED:** tune prefetch (`LazyLayoutCacheWindow`, `NestedPrefetchScope`) only after item-level fixes; measure on release + R8 + real device.
- **Verify:**
  - [ ] Release build on a real device reduces dropped frames; insert/remove/reorder preserves scroll/focus/expansion state and `animateItem()` animates cleanly.
  - [ ] Layout Inspector counts plateau during steady scroll; `@TraceRecomposition` fires only on real state changes; `composables.txt` shows `restartable skippable` with `stable`/`runtime` params.

## References

- Sibling skills: [stabilizing-compose-types](../stabilizing-compose-types/SKILL.md), [deferring-state-reads](../deferring-state-reads/SKILL.md), [choosing-derivedstateof](../choosing-derivedstateof/SKILL.md).
- Android Developers — [Lists and grids](https://developer.android.com/develop/ui/compose/lists), [Performance overview](https://developer.android.com/develop/ui/compose/performance), [Performance codelab](https://developer.android.com/codelabs/jetpack-compose-performance), [Compose 1.8 release notes](https://android-developers.googleblog.com/2025/04/whats-new-in-jetpack-compose-april-25.html).
- Ben Trengrove — [Debugging recomposition](https://medium.com/androiddevelopers/jetpack-compose-debugging-recomposition-bfcf4a6f8d37); Chris Banes — [Compose performance](https://chrisbanes.me/tags/jetpack-compose-performance/); skydoves — [compose-performance](https://github.com/skydoves/compose-performance).
