# Ownership, Data Flow, and Layer Responsibilities

Reference for `kotlin-project-architecture-review` (dimensions 1–10).

## 1. Single source of truth
- **Expect**: One writable owner per key data type; explicit repo ownership; local persistence as SSOT in offline-first/cache-backed flows; coherent ownership across memory, persistence, network, and UI.
- **Flag**: Multi-layer independent mutation; UI owning durable business state; network payloads treated as truth where local ownership is needed; ad hoc merging across memory/persistence/remote; feature caches bypassing SSOT.

## 2. Unidirectional data flow
- **Expect**: Events → state holder → immutable state from data/domain → UI renders; restoration and background refresh follow the same pipeline.
- **Flag**: Composables calling repos directly; business logic in rendering; scattered state mutation; one-off effects (navigation, snackbar, toast, permissions) mixed into persistent state; side-entry flows bypassing the state pipeline.

## 3. Android component entry-point discipline
- **Expect**: Activities/Fragments host UI & lifecycle; Services run real background work only; BroadcastReceivers stay thin and delegate quickly; ContentProviders are intentional (not shortcuts); explicit delegation survives process death, restart, background delivery, and external invocation.
- **Flag**: Business rules, repo coordination, transport parsing, or data orchestration in Activities/Fragments; Services as dumping grounds; inline orchestration in BroadcastReceivers; entry points acting as SSOT; hidden assumptions instead of explicit delegation.

## 4. UI layer responsibilities
- **Expect**: Rendering and interaction only; state holders mediate lower layers; presentation-shaped UI models; explicit loading/success/empty/error/partial-data/retry states; formatting at presentation edge.
- **Flag**: UI orchestrating repos/data sources; DTOs reaching UI; large inline business transformations; UI interpreting backend semantics.

## 5. State-holder quality
- **Expect**: Clear state holder (ViewModel/presenter/reducer) with one immutable observable state output, separate one-time effects, user actions as inputs, no UI business logic, traceable inputs/outputs, and consistency across similar screens.
- **Flag**: Missing state holder on complex screens; god-object state holder; public mutable state or two-way bridges; effects conflated with persistent `UiState`; absorbing repo/use-case/coordinator duties.

## 6. Domain layer usage
- **Expect**: Optional layer for complex/reusable business logic; models independent of UI, transport, and frameworks; use cases own real decisions and add clarity.
- **Flag**: Pass-through/forwarding-only domain ceremony; framework/UI/transport deps in domain; duplicated reusable rules across state holders; domain omitted despite shared/complex rules.

## 7. Data layer responsibilities
- **Expect**: Repos expose app/domain outputs, centralize writes/coordination, resolve multi-source conflicts, hide transport/persistence specifics, and own cache/refresh/invalidation/reconciliation.
- **Flag**: Endpoint-mirroring repos; UI/state holder coordinating local+remote; transport/persistence leaking upward; ambiguous refresh/invalidation/reconciliation; overly generic repos failing to own data decisions.

## 8. Failure model & error-handling architecture
- **Expect**: Consistent project-wide failure model; deliberate surfacing; normalized data errors; presentation-edge user messages; retryable vs non-retryable distinction; structured handling of cancellation, timeout, auth, validation, partial-data, and degraded states.
- **Flag**: Strings as error model; per-layer invented contracts; raw transport errors shown to users; arbitrary cross-feature differences; scattered opaque error paths.

## 9. Layering & separation of concerns
- **Expect**: `UI` → `state-holder` → optional `domain` → `data/repos/persistence` → `platform integration`, with explicit stable mapping.
- **Flag**: One file/module mixing UI, networking, mapping, and rules; repo impls in state holders; DTOs as domain/presentation models; platform SDK types in shared business code; abstractions misaligned with ownership.

## 10. Dependency boundaries & lifetime
- **Expect**: Clear dependency ownership; stateful collaborators scoped to feature/screen/session/app lifetime; explicit testable construction; no lifetime mismatches (short-lived holding long-lived or vice versa).
- **Flag**: Ad hoc instantiation of major collaborators in feature code; over-long lifetimes; implicit dependency access or service-locator patterns obscuring ownership.
