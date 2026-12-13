# KMP-Specific Concerns, Backward Compatibility, and Rollout Safety

Reference for `kotlin-kmp-code-review`.

## Backward Compatibility & Migration Safety

- Use tolerant readers, defensive boundary parsing, explicit fallbacks for unknown/missing values, migration paths for storage/serialization changes, and safe degradation for feature flags/capability checks.
- *Flag*: brittle enum/string or required-field assumptions; breakage on unknown enum values or new backend fields; serialization/local-model changes breaking or misinterpreting old cached/persisted state; simultaneous client/backend upgrade assumptions.

## Rollout & Feature Isolation

- Support incremental release via graceful degradation, isolated feature boundaries, and backend capability checks when the backend lags the client.
- *Flag*: hard-wired unfinished dependencies; weak handling of unavailable backend capabilities; risky new flows tightly coupled to unrelated flows or unable to degrade under partial rollout.

## KMP-Specific Concerns

- *Flag*: unnecessary platform divergence; unjustified platform splits of common code; non-portable APIs; inconsistent iOS/Android behavior; cross-target threading assumptions that break on some targets; shared code hurting testing/portability; hidden platform differences; indirect shared dependencies on platform-only behavior; overly wide/leaky platform abstractions.

If the change alters source-set placement, shared-vs-platform ownership, or target-specific architectural boundaries, explicitly state it also warrants `kotlin-project-architecture-review`.
