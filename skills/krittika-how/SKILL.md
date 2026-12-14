---
name: krittika-how
description: >-
  AST-grounded runtime behavior explorer. Traces exact call paths, state mutations,
  layering boundaries, and hot-path bottlenecks using verified file:line citations
  before editing code.
---

# `/krittika-how` — Grounded Behavior Explorer

Trace how a system or function executes **without guessing** (inspired by `pstack` `how` + L6 runtime auditing):

1. **Locate Entrypoints & AST Trace:**
   ```bash
   krittika trace <file> <symbol> --repo-dir .
   ```
   Extract exact `definition`, `calls`, and repository `references` with verified `file:line` locations.
2. **Map Execution & Layering:** Inspect each callee in the path and map `entrypoint -> caller (file:line) -> callee (file:line) -> state mutation / I/O`. Identify where new code or seams belong in the existing module architecture.
3. **L6 Performance, Latency & Memory Checks:**
   - Flag `O(n^2)` nested loops/linear scans, repeated `re.compile`/parser construction inside loops, and N+1 network/DB/RPC round-trips.
   - Flag blocking sync I/O (`requests`, `time.sleep`, `subprocess.run`, sync file I/O) inside `async def` event loops.
   - Check memory ownership: unbounded `.read()`/`list()` buffering vs. streaming generators, unclosed handles/sockets, and unnecessary copies on hot paths.
4. **Verify Edge Branches:** Inspect timeouts, cancellations (`CancelledError`, `GeneratorExit`), retries, and `None`/empty inputs.
5. **Report:** Return a concise step-by-step trace where every symbol, file path, and line number was directly observed.

## Anti-Patterns
- Guessing call paths from memory or symbol names without reading the actual implementation.
- Citing unverified line numbers or skipping sync/async boundary crossings.
