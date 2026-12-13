---
name: performance-concurrency-advisor
description: Diagnose and improve performance, throughput, latency, and concurrency in Kotlin + Spring backends using real signals (metrics, traces, SQL, thread/heap dumps). Use for slow endpoints, pool saturation, blocked coroutines/WebFlux event loops, N+1, lock contention, or caching/parallelism tradeoffs; for Compose UI perf use `auditing-compose-performance`.
metadata:
  short-description: "Diagnose bottlenecks with real signals"
  author: Kotlin
  source: https://github.com/Kotlin/kotlin-backend-agent-skills/tree/main/.agents/skills/performance-concurrency-advisor
---

# Performance & Concurrency Advisor

## Gather Evidence First
- Collect latency percentiles (averages hide bursty tail pain), throughput, error rate, slow traces, SQL counts/explain plans, Hikari/thread-pool/event-loop/queue metrics, thread dumps, heap/GC signals, and recent changes. Never optimize without measurement.
- Watch measurement biases: coordinated omission in load tests, container CPU/memory limits and JDK container-awareness, warm-up (JIT, cache fill, pool priming) vs. steady state, and nonlinear queueing latency under utilization. Do not trust local benchmarks alone for concurrent/I/O-heavy paths.

## Diagnose By Layer
Check: DB query count/latency · connection-pool contention · downstream HTTP/messaging latency · thread-pool starvation/scheduler misuse · reactive event-loop blocking · serialization/payload overhead · lock contention/transaction scope · cache misses/invalidation churn · CPU/allocation pressure.

## Optimization & Concurrency Rules
- Eliminate unnecessary work before parallelizing; if SLO-bound by a dependency, favor isolation and graceful degradation over local micro-optimization.
- Fix N+1 first—it amplifies latency and load (relieving pool pressure and DB CPU together).
- Never enlarge pools reflexively: bigger pools on a slow DB worsen tail latency; size Hikari to DB capacity and workload, not just CPU count.
- Separate I/O-bound vs. CPU-bound work before adding async/parallelism; parallelizing downstream calls can cut mean latency while worsening saturation and timeouts.
- Blocking on WebFlux or coroutine event loops is catastrophic even when mean latency looks fine. Check hidden blocking boundaries and context switches before blaming reactive/coroutines; `Dispatchers.IO` offloads blocking but can hide architectural mismatch and add context switching.
- Verify coroutine/reactive context propagation for transactions, security, and MDC when tracing/debugging.
- Keep transaction scopes short—long transactions and locks surface as latency spikes tied to pool saturation and retries.
- Avoid shared mutable in-memory state in horizontally scaled services; use backpressure, bulkheads, or bounded queues over unbounded parallelism.
- Never add caches reflexively: require invalidation, warm-up, and cardinality discipline.
- After DB fixes, inspect large object graphs, verbose JSON, and repeated mapping; fix allocation churn before tuning GC/JVM flags.
- Call out throughput vs. tail-latency or operator-clarity tradeoffs explicitly—they often move opposite ways.

## Output Contract
- `Observed bottleneck`: primary limiting resource or contention point.
- `Evidence`: metrics, traces, code path, or SQL supporting it.
- `Recommended change`: smallest high-impact fix.
- `Tradeoffs`: improvements vs. new risks.
- `Verification`: benchmark, metric, or load-test signal expected to improve.
