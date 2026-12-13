---
name: krittika-statechart
description: >-
  Explicit state-machine modeling for concurrent, async, retry, and lifecycle code.
  Eliminates implicit boolean flags and verifies every transition via krittika verify.
---

# `/krittika-statechart` — Explicit State-Machine Discipline

Replace implicit boolean flag soup with explicit, bounded state transitions:

1. **Enumerate States & Events:** Replace ad-hoc boolean combinations (`is_closing`, `has_retried`, `pending`) with an explicit state enum and an allowed `(state, event) -> next_state` transition table.
2. **Single State Owner:** Assign exactly one owner responsible for transitions and deterministic rollback/cleanup on cancellation, timeout, or `GeneratorExit`.
3. **L6 Concurrency, Latency & Memory Checks:**
   - Serialize state transitions atomically (e.g., SQLite `BEGIN IMMEDIATE` + `WAL`, or `asyncio.Lock` held *only* across in-memory state updates — never across `await` or network/disk I/O).
   - Bound retry counts, backoff ceilings, and in-flight state maps so abandoned keys cannot leak memory unboundedly.
   - Ensure duplicate events/retries are idempotent.
4. **Verify Transitions & Seal Proof:** Write tests covering illegal transitions, duplicate events, and teardown unwind, then run:
   ```bash
   krittika verify --diff-file /tmp/pr.diff --base-log /tmp/red.log --patch-log /tmp/green.log --repo-dir .
   ```

## Anti-Patterns
- Holding a mutex or `asyncio.Lock` across network, subprocess, or disk I/O.
- Using `N` boolean flags (`2^N` implicit states) or swallowing `CancelledError`/`GeneratorExit` without unwinding resources.
