# KMP Source Sets, Modularity, and Entry Surface

Reference for `kotlin-project-architecture-review` (dimensions 11–15).

## 11. Source-set correctness in KMP
- **Expect**: `commonMain` compiles cleanly for all declared targets; target-specific code is isolated; placement follows compilation reality (not convenience); extensible to new targets; no accidental over-sharing.
- **Flag**: Platform APIs/deps leaking into `commonMain`; assuming one platform's lifecycle, resources, filesystem, or navigation; pushing code to `commonMain` solely for deduplication despite poor abstraction fit.

## 12. Shared vs platform-specific boundaries
- **Expect**: Share the right code; keep native concerns at edges; small justified `expect`/`actual`; minimal clear abstractions keeping meaningful platform differences visible.
- **Flag**: Platform code leaking into business logic; large `expect`/`actual` owning feature logic; native/vendor types spreading through shared modules; vague abstractions hiding behavioral differences; portability cost without reuse benefit.

## 13. Module boundaries & modularization
- **Expect**: Single clear purpose per module; minimal intentional deps; narrow public APIs; genuinely shared common modules; cohesive feature ownership aligned to real ownership, not folder aesthetics.
- **Flag**: Direct deps between unrelated features; `common`/`shared`/`core` dumping grounds; broad visibility for convenience; overly coarse or fragmented granularity; theoretical modules adding coupling/indirection.

## 14. Navigation & Android component interaction
- **Expect**: Clear navigation ownership; coherent typed routes; predictable start-destination and back behavior; explicit/implicit intents and deep links converge cleanly into the same architecture.
- **Flag**: Deep links/intents bypassing architecture; brittle stringly-typed routes; hidden navigation assumptions; divergent feature entry points by arrival path; split navigation ownership.

## 15. Manifest & exported surface
- **Expect**: Manifest reflects real architectural surface; Activities/Services/ContentProviders declared appropriately; BroadcastReceivers declared or registered intentionally; intent filters only for real external entry points; privileged/admin flows isolated; bounded, justified exports.
- **Flag**: Accidental manifest exposure; unclear entry points from declarations; unnecessary externally reachable components; manifest/ownership drift; over-broad exported surface.
