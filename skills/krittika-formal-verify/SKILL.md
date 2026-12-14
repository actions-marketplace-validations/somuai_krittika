---
name: krittika-formal-verify
description: >-
  Property-based, contract, and invariant verification workflow backed by
  krittika verify and deterministic proof receipts.
---

# `/krittika-formal-verify` — Contract & Invariant Verification

Prove invariants under adversarial conditions before sealing the PR:

1. **State Formal Invariants:** Write explicit preconditions, postconditions, and conservation laws (atomicity, zero leaked handles/tasks, monotonic state transitions, bounded memory/retries, `O(n)` complexity bounds).
2. **Adversarial & Property Tests:** Test boundary inputs, fault injection (`OSError`, `TimeoutError`, `CancelledError`, `GeneratorExit`), and concurrent contention rather than happy-path mocks.
3. **L6 Resource & Latency Assertions:** Verify bounded allocations/buffer sizes, zero unclosed file descriptors or sockets, and deterministic convergence without `time.sleep` waits.
4. **Seal & Audit the Proof:**
   ```bash
   krittika verify --diff-file /tmp/pr.diff --base-log /tmp/red.log --patch-log /tmp/green.log \
     --repo-dir . --receipt .krittika/proof_receipt.json
   krittika-gate audit-bundle --diff-file /tmp/pr.diff --repo-dir . \
     --red-log /tmp/red.log --green-log /tmp/green.log
   krittika pr-body --diff-file /tmp/pr.diff --receipt .krittika/proof_receipt.json --repo-dir .
   ```

## Anti-Patterns
- Treating happy-path unit tests with mocked I/O as proof of invariant preservation.
- Skipping fault-injection on cleanup/rollback paths or shipping without a verified `proof_sha256` receipt.
