---
name: krittika-architect
description: >-
  Upfront system designer with deterministic blast-radius budgets. Compares two
  structural designs, assigns single state ownership, and defines the Red-on-Base
  test first.
---

# `/krittika-architect` — Upfront System Designer

Design the cleanest minimal change **before** writing production code:

1. **Measure Pre-Edit Fanout:**
   ```bash
   krittika blast-radius --repo-dir . --symbol <target> --max-callers 20
   ```
2. **Compare Two Structural Shapes:** Sketch two concrete designs (interfaces, types, module seams, single state owner).
3. **Pick Single-Owner Cleanest Option:** Choose the option with shallow nesting, zero duplicated logic, and minimal caller complexity.
4. **L6 Performance, Latency & Memory Checks:**
   - Design for zero extra hot-path allocations, zero N+1 round-trips, bounded memory (streaming over buffering), and short lock critical sections.
   - Keep sync/async (or streaming/non-streaming) variants sharing pure core logic without duplicating state machines.
5. **Set Blast-Radius Budget & Negative Proof:** Define `--max-files` and `--max-added-lines` (enforced by `krittika-gate check-diff`) and specify the exact deterministic test that fails on `origin/main` (`RED`) and passes on patch (`GREEN`).
6. **Generate Compliant PR Body:**
   ```bash
   krittika pr-body --diff-file /tmp/pr.diff --receipt .krittika/proof_receipt.json --repo-dir .
   ```

## Anti-Patterns
- Implementing the first design that comes to mind without comparing two structural options.
- Splitting state ownership across multiple flags/classes or expanding public API surface unnecessarily.
