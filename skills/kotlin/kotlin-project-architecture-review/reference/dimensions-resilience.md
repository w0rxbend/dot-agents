# Security, Resilience, and Long-Term Evolution

Reference for `kotlin-project-architecture-review` (dimensions 16–22).

## 16. Security & privacy architecture
- **Expect**: Authorization never UI-only; explicit external input boundaries; defensive architectural handling of deep links, WebView, URLs, intents, files, and external IDs; sensitive data in minimum layers; privileged/admin flows isolated; non-leaking logging/analytics; bounded session/auth transitions (including logout & role changes).
- **Flag**: UI-only permission checks; trusted client state for privileged ops; external inputs bypassing ownership; sensitive data spreading across unneeded layers; unguarded backend-auth assumptions; unclear post-logout/role-change state; observability requiring sensitive data logging.

## 17. Responsiveness & configuration resilience
- **Expect**: UI state resilient to config changes; structured (not bolted-on) adaptive layouts; state holders surviving lifecycle/config changes appropriately; no single form-factor/platform hard-coding; restoration and re-entry preserving ownership.
- **Flag**: Fragile config-change handling; adaptive layouts requiring feature-logic rewrites; single device-class/platform assumptions; structurally incompatible restored vs fresh data paths.

## 18. Resources & presentation boundaries
- **Expect**: Localization/resources in presentation/platform layers; no hard-coded display values in shared logic; locale-sensitive formatting at presentation edge (not repos/use cases); evolvable across locales, configs, and densities.
- **Flag**: User-facing strings assembled/formatted in repos or use cases; locale-sensitive business rules; presentation constants buried in data/domain; single language/locale/density/config assumptions.

## 19. Observability & diagnosability
- **Expect**: Diagnosable paths for key flows; production-sufficient failure context without sensitive data; structural hooks for logging/analytics/error capture on high-risk ops; clear runtime fault ownership.
- **Flag**: Critical flows failing silently; diagnostics only in UI paths; unclear feature/runtime fault ownership; boundary-crossing bolted-on observability; no architectural place to capture/correlate failure context.

## 20. Backward compatibility, migration & rollout safety
- **Expect**: Tolerates partial backend rollouts; survives unknown enum values, missing/extra fields; persistence changes include migration plans; old/new app coexistence; graceful degradation and explicit capability-mismatch branching.
- **Flag**: Synchronized backend+client upgrade assumptions; unmigrated persisted model changes; assuming server capabilities always exist; unknown values breaking flows; all-at-once rollout coupling; no clean capability-branching point.

## 21. Testability as architecture
- **Expect**: Isolated unit-testable business rules; pure testable mappers; repos testable with fakes/mocks; state holders testable without UI; testable failure paths; thin platform entry points.
- **Flag**: Logic trapped in Activities/Services/Receivers; E2E-only testability; hidden global state; overly implicit untestable async coordination.

## 22. Consistency with existing patterns
- **Expect**: Extends existing module, state-holder, and repo patterns; justifies new abstractions; matches surrounding features; avoids parallel patterns.
- **Flag**: Unjustified competing style; different mental models for similar features; local fix creating long-term inconsistency; undocumented bypass of existing patterns.
