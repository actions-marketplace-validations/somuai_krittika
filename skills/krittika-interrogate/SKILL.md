---
name: krittika-interrogate
description: >-
  Pre-implementation edge-case, failure-mode, and contract interrogation protocol
  before writing code or opening a PR.
---

# `/krittika-interrogate` — Pre-Code Edge-Case Interrogation

Before editing any code, answer these **5 questions** with `krittika trace` / `krittika history` / `krittika blast-radius` evidence:

1. **Invariant:** What exact postcondition is violated right now, and what deterministic test proves it fails on `origin/main`?
2. **Sync/Async & Streaming Symmetry:** Does the codebase have sync/async or streaming/non-streaming variants that must stay in parity without blocking the event loop?
3. **Boundary Inputs & Resource Bounds:** What happens on `None`, empty collections, `<= 0`, `NaN`/`inf`, large payloads (memory bound / OOM risk), cancellation, or `OSError` during cleanup?
4. **Concurrency, Lock Contention & Idempotency:** Can two callers or retries race on shared state, hold locks over I/O, or clobber files (require atomic `NamedTemporaryFile` + `os.replace`)?
5. **Minimal Blast Radius & Hot-Path Cost:** Run:
   ```bash
   krittika blast-radius --repo-dir . --symbol <target> --max-callers 20
   ```
   Verify the smallest surgical diff fixes the root cause with zero `O(n^2)` or hot-path latency regressions.

## Anti-Patterns
- Jumping straight to edits after reading only the error message or stack trace.
- Ignoring cleanup/rollback failure paths or assuming single-threaded execution for shared state.
