# Persistence, Caching, Source of Truth, Security, and Privacy

Reference for `kotlin-kmp-code-review`.

## Persistence, Caching & SSOT

- Enforce explicit SSOT, narrow persistence boundaries, testable invalidation/refresh contracts, reconciliation for optimistic/partial updates, idempotent retries (no duplicate writes), safe process-death restoration, and coordinated pagination + cache state.
- *Flag*: unclear SSOT; unowned state duplicated across memory/persistence/UI; stale cache risks; ad hoc local/remote merging in VM/UI; leaking persistence models; optimistic updates without reconciliation; missing invalidation/refresh or hidden refresh assumptions; silent fallback to stale/partial data; partial failures leaving inconsistent local state.

## Security & Privacy

- Apply least-privilege handling of sensitive fields, privacy-safe logging/analytics, explicit trust boundaries, defensive validation of external inputs, clear UX-gating vs authorization separation, and complete session cleanup/recovery.
- *Flag*: insecure secret/token handling or sensitive local storage; PII/secrets logged, cached, passed through unneeded layers, or sent to analytics/crash reporting; UI-only role/permission checks or trusting client state/hidden UI as authorization; unsafe backend-auth assumptions; weakly isolated admin/privileged flows; unvalidated external input, IDs, routes, URLs, deep links, WebViews, files, URIs, or user content; raw internal/backend errors exposed to users; stale session state after logout or cached privileged data leaking to lower-privilege users.
