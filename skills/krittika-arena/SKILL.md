---
name: krittika-arena
description: >-
  Proof-backed multi-candidate /swarm arena. Spawns parallel candidate patches in
  isolated branches and picks the winner using krittika-gate audit-bundle and
  minimal blast radius.
---

# `/krittika-arena` — Proof-Backed Multi-Candidate Arena

For high-risk fixes or refactors, compete 2–3 candidate implementations instead of trusting a single first-try patch:

1. **Spawn Candidates:** Run 2–3 `/swarm` workers in isolated `branch` workspaces against the same Red-on-Base reproduction test.
2. **Objective Scoring (No Vibes):**
   ```bash
   krittika arena --base-ref origin/main --test-cmd "<test_cmd>" --branches <b1> <b2> --repo-dir .
   ```
   Every candidate is scored deterministically via `krittika prove` + `krittika-gate audit-bundle`:
   - Must pass `audit-bundle` (`exit 0`, `findings: []`, valid `proof_sha256` & `bundle_sha256`).
3. **L6 Performance, Latency & Memory Tie-Breaker:**
   - Reject any candidate that introduces `O(n^2)` loops, unbounded memory buffers, or blocking I/O in `async` paths.
   - Among clean candidates, prefer lowest `files_changed + added_lines` (`krittika blast-radius`), cleanest types/lint, and strongest edge-case coverage.
4. **Graft & Re-Verify:** Merge the winning candidate (grafting any superior edge-case test from runner-up) and re-run:
   ```bash
   krittika verify --diff-file /tmp/pr.diff --base-log /tmp/red.log --patch-log /tmp/green.log --repo-dir .
   ```

## Anti-Patterns
- Picking a winner by intuition or smallest diff alone when it hides a hot-path latency or memory regression.
- Leaving losing candidate branches/worktrees uncleaned after selection.
