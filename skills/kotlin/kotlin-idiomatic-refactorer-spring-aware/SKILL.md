---
name: kotlin-idiomatic-refactorer-spring-aware
description: Refactor Kotlin + Spring JVM backend code toward idiomatic design without breaking Spring proxies, Jackson serialization, JPA persistence, config binding, or public contracts. Use for cleaning Java-flavored Kotlin, domain modeling, or boilerplate reduction in Spring services; for KMP/Compose refactors use `kotlin-kmp-refactor-safety`.
metadata:
  short-description: "Refactor Kotlin without breaking Spring"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/kotlin-idiomatic-refactorer-spring-aware
---

# Kotlin Idiomatic Refactorer (Spring-Aware)

## Workflow
1. Read implementation, tests, public signatures, annotations, serialization/persistence boundaries, build plugins, and module conventions.
2. Characterize behavior via tests or callers; classify code role (transport DTO, domain logic, JPA entity, config, framework glue).
3. Apply the smallest incremental move that makes invalid states unrepresentable or cuts real complexity (skip aesthetics-only churn under non-trivial risk).
4. Re-verify proxy, serialization, persistence, and contract compatibility.

## High-Value Kotlin Moves
- Prefer constructor injection and immutable dependencies.
- Use exhaustive `when` over `sealed class`/`sealed interface` for closed module-boundary result/error domains.
- Use `data class` for pure transport/value models—never for JPA entities; guard against `copy()` bypassing explicit domain invariants or auditable/transactional transitions.
- Use `value` classes for domain primitives only when Jackson, JPA, validation, and map keys support them safely.
- Replace scattered `!!` with explicit null-handling without silently altering distinct `null`, absent, and default API semantics.
- Use extension functions only when they aid discoverability without obscuring ownership or implicitly crossing architecture layers.

## Spring, Language & Compatibility Guardrails
- **Spring & binding**: keep proxy-reliant classes/methods open (`plugin.spring`), preserve bean boundaries, and check Jackson/`@ConfigurationProperties` before changing DTO/config constructors.
- **Clarity & debuggability**: avoid scope-function chains, dense expression one-liners, generic helper abstractions, or reified/DSL utilities that hide control flow, receiver identity, side effects, transactions, logging, stack traces, or Java interop.
- **Collections & laziness**: `Sequence` is not automatically faster (especially around JPA or repeated iteration); Kotlin read-only collections (`List`, `Map`) do not guarantee immutable backing collections.
- **Contracts & binary compatibility**: never change public contracts silently; in shared/library modules review source and binary compatibility separately—public `inline` functions, default arguments, and generated overloads break binary compatibility easily.

## Output Contract
- `Refactoring intent`: quality problem solved.
- `Safe transformations`: appropriate Kotlin improvements.
- `Framework constraints`: Spring, Jackson, JPA, or config limits.
- `Minimal patch plan`: ordered incremental steps.
- `Verification`: tests or runtime checks protecting behavior.
