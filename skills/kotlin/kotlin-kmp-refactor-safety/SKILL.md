---
name: kotlin-kmp-refactor-safety
description: Use when the task is primarily a refactor, migration, reliability hardening, or architectural cleanup of existing Kotlin Multiplatform code — scope control, behavioral preservation, migration safety, compatibility, observability, and rollback planning.
allowed-tools: Read, Grep, Glob
license: Apache-2.0
metadata:
  author: Mariano Miani
  version: "1.1.0"
---

# KMP Refactor Safety

Change discipline and reviewability for KMP refactors, migrations, reliability hardening, and cleanup (not greenfield features; pair with architecture/style/testing skills). Goal: minimal diff surface, safe review/merge, zero competing implementations, regression resistance.

## Non-Negotiables

1. **Scope control**: Touch only required files; no opportunistic rewrites, reformatting, renaming, unrelated cleanup, or broad mechanical diffs unless requested.
2. **No parallel implementations**: Never leave old and new paths active simultaneously. End state: old path deleted, OR gated behind a **feature flag** with explicit removal plan (TODO + tracking issue). Move SSOT ownership once and rewire callers deterministically.
3. **Preserve public contracts**: Keep interfaces, model shapes, routes/endpoints, and config surfaces stable. If breaking is required: update all call sites in the same change-set, document in PR/release notes, and add compatibility/intent tests.
4. **Phased rollout**: (1) **Foundation** — add new abstraction (manager/store/service) wired with zero behavior change -> (2) **Adoption** — migrate call sites incrementally -> (3) **Lock-in** — delete old path or gate default-off, make new path default -> (4) **Cleanup** — delete dead code, consolidate config. Never ship an unflagged ambiguous half-state.
5. **Redacted observability**: Log/measure edge-case transitions (auth, payments, retries, background/foreground, webhooks, state restore). Never log secrets (tokens, passwords, codes, PII); emit only booleans/branch decisions, status codes, op names, and hashed/truncated IDs (e.g., last 4 chars); keep logs production-safe or disableable.
6. **Tests included**: Add unit tests (pure logic, transitions, mappers) and regression tests for the motivating failure mode covering success, failure, and concurrency/race paths (mutex, retry, idempotency) with deterministic inputs/assertions.
7. **Idempotency & re-entrancy**: Repeating events (callbacks, deep links, webhooks, background resume) must handle duplicates safely, validate inputs before side effects, and allow retries without corrupting state.
8. **Compatibility & migration safety**: Gate risky behavior changes via versioning/flags; centralize data/config migrations in one place; for data-shape changes, define a transitional support window and rollback strategy (or non-destructive migration).
9. **Performance & resource safety**: Avoid new hot-path disk/network reads (e.g., per-request storage reads); cache with explicit invalidation when correctness needs it; bound retries (max 1 retry unless specified) and prevent loops.
10. **PR hygiene**: Small coherent commits, avoid unnecessary block reordering, include PR notes: **What changed**, **Why**, **How to test**, **Flags/migration steps**, **Rollback plan** (if relevant).

## Quick Refactor Checklist

- [ ] Single source of truth after refactor
- [ ] No stale in-memory state alongside persisted state (unless intentionally synced)
- [ ] No competing interceptors/validators/plugins overwriting each other
- [ ] Duplicate events/callbacks handled idempotently
- [ ] Explicit failure modes—no silent data loss or unintended logouts
- [ ] Tests cover motivating regression and key edge cases
- [ ] Migration/flag/rollback notes included
