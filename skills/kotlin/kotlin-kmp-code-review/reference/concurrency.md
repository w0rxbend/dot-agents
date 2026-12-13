# Coroutines, Threading, and Race-Condition Safety

Reference for `kotlin-kmp-code-review`.

## Coroutines & Threading (Strict)

- **Dispatchers**: Run IO/network/DB and heavy mapping/sorting off main; inject dispatchers where testable; keep thread decisions visible; return to main only where needed.
  - *Flag*: blocking or CPU-heavy work on main (including UI/ViewModel transforms); ambiguous threading; late heavy mapping/sorting; missing dispatcher injection; pointless thread hopping.
- **Cancellation**: Tie work to lifecycle-appropriate structured scopes; make `supervisorScope`/`coroutineScope` intentional; never turn `CancellationException` into a generic failure.
  - *Flag*: broad `catch` swallowing cancellation; non-cancellable long loops; unstructured or leaking child jobs.
- **Exceptions**: Map errors explicitly to domain types while preserving cancellation.
  - *Flag*: silent failures; overbroad `try/catch`; missing recovery paths; unmapped transport/domain/UI errors; vague error states lacking observability; blanket `runCatching` hiding failure semantics/cancellation; fallbacks masking faults.
- **Streams (`Flow`, `StateFlow`, `SharedFlow`)**: Keep clear ownership, feature-aligned collector lifetimes, intentional hot/cold and `stateIn`/`shareIn` policies, and VM-prepared state.
  - *Flag*: wrong hot vs cold choice; multiple collectors duplicating upstream work; replay/buffer or `stateIn`/`shareIn` misuse; raw stream collection in UI; publicly exposed mutable streams; configs risking replay bugs or dropped events.

## Concurrency & Race Safety

Choose latest-wins vs first-wins intentionally, guard duplicate actions, and keep concurrent state updates deterministic.
- *Flag*: duplicate submissions from repeated taps/events; stale responses overwriting newer/restored state; unsafe concurrent mutation; missing debounce/throttle on rapid input; non-idempotent retries replaying destructive actions; conflicting pagination/refresh/load or optimistic-UI vs server races; uncoordinated duplicate resource requests; accidental latest-wins vs first-wins; racing state paths triggering duplicate navigation/effects.
