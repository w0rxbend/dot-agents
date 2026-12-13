# Build your Published Artifacts Securely (`build-published-artifacts-securely`)

**Rule:** Publish from a fresh, isolated, ephemeral build so artifacts are verifiably built from source. Requires `builds_should_be_reproducible` as its prerequisite.

**Advisory only (not evaluated against project files; no `Don't`/`Do`):** report once as standing advice whenever the build publishes (never as a violation or pass; do not inspect CI configs or name CI products).

Checklist for the publishing environment:
- No incremental/local builds on the publish path (avoids propagating compromised prior outputs).
- Remote build cache disabled during publishing (avoids stale/tampered cache entries).
- Ephemeral, non-reused workspace/machine (no workstation or long-lived runner state).
