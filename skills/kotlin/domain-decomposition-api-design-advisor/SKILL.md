---
name: domain-decomposition-api-design-advisor
description: Decompose business scope into bounded contexts, module/service boundaries, workflows, and API/event contracts for Kotlin + Spring backends before coding. Use for new features, services, redesigns, underspecified requirements, consistency/idempotency boundaries, or ADR tradeoffs; not for KMP/UI architecture.
metadata:
  short-description: "Decompose scope before code exists"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/domain-decomposition-api-design-advisor
---

# Domain Decomposition & API Design Advisor

## Gather Inputs
- Business goals, user journeys, success criteria.
- Constraints: SLA, throughput, latency, audit, privacy, compliance, retention, multi-tenancy, data residency.
- Existing boundaries, shared data, integration points, failure/retry expectations (money, inventory, identity, messaging).
- Team topology, ownership, deployment cadence, support rotation (for multi-team/long-lived systems).

## Decomposition Workflow
1. Split into use cases and state transitions; identify core nouns, aggregates, invariants, and decision points.
2. Map strong vs. eventual consistency; weigh read-your-write UX/support costs before accepting eventual consistency.
3. Separate commands from queries only when it adds clarity, not by default.
4. Map external actors/dependencies, then choose the narrowest boundary: package → module → modular-monolith bounded context → separate service.
5. Design API and event contracts only after ownership and invariants are settled.

## Boundary & Architecture Rules
- Prefer a modular monolith/module boundary over microservices unless independent deploy, ownership, or scaling justifies distributed transactions, duplicated auth, and fractured observability.
- Draw boundaries around invariants and ownership, not CRUD screens; modules that always change together are one context.
- A boundary is real only if dependency direction, data ownership, and failure handling agree; minimize concepts needed in working memory per change.
- Shared DB tables across services are a warning sign: separate reference-data sharing from operational write ownership, and never let reporting/analytics queries dictate write ownership.
- Use anti-corruption layers instead of forcing one ubiquitous language across contexts; use sagas/process managers only when business spans consistency boundaries.
- Event choreography without clear ownership, replay, and recovery semantics creates ambiguity, not decoupling.
- Define each boundary's failure story (retries, compensation, partial success) before finalizing.

## API & Kotlin Modeling Rules
- Start from consumer use cases, not internal data shape; separate public, partner, internal sync, and async event contracts (public vs. internal orchestration APIs rarely match).
- Specify idempotency, concurrency, versioning, and error semantics; choose sync request-response only when latency, consistency, and dependency reliability fit.
- Favor additive evolution, stable machine-readable codes, and behavioral (not just field-level) compatibility across client generations.
- Kotlin: `sealed` hierarchies for closed state machines/outcomes; `value` classes for domain primitives when stack-supported; keep DTOs strictly transport-only; use nullability for domain meaning, not missing analysis.
- Record rejected alternatives and why they lost in ADRs, not only the chosen option.

## Output Contract
- `Problem framing`: use cases, constraints, unknowns.
- `Proposed boundaries`: module/service split and ownership.
- `Consistency map`: transactions, idempotency, eventual consistency.
- `API or event contracts`: commands, queries, error semantics.
- `Tradeoffs`: why this boundary beats alternatives.
- `ADR outline`: decision, rejected options, rationale, follow-up risks.
