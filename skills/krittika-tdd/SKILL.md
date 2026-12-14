---
name: krittika-tdd
description: >-
  Cryptographically receipted Red-on-Base -> Green-on-Patch workflow using
  krittika prove and krittika-gate audit-bundle.
---

# `/krittika-tdd` — Proof-Receipted TDD

Every fix requires verifiable negative proof before and after patching (inspired by `pstack` `tdd` & `show-me-your-work`):

1. **Reproduce Red-on-Base First:** Write a deterministic failing test against `origin/main` that fails for the exact reported bug (never a syntax or missing-import error).
2. **Prove & Receipt:**
   ```bash
   krittika prove --base-ref origin/main --test-cmd "<test_cmd>" --repo-dir . \
     --base-log /tmp/red.log --patch-log /tmp/green.log --receipt .krittika/proof_receipt.json
   ```
   (Or use `--base-cmd` / `--patch-cmd` when base and patch commands differ.)
3. **Audit Bundle:**
   ```bash
   krittika-gate check-proof --red-log /tmp/red.log --green-log /tmp/green.log --diff-file /tmp/pr.diff
   krittika-gate audit-bundle --diff-file /tmp/pr.diff --repo-dir . --red-log /tmp/red.log --green-log /tmp/green.log
   ```
   Confirm `exit 0` with `has_red_proof: true`, `has_green_proof: true`, and `has_skipped_or_relaxed: false`.
4. **L6 Performance, Latency & Memory Checks:**
   - Assert observable behavior, state transitions, bounded memory/iteration counts, and resource cleanup (`close()`, context managers) — never mock call counts alone.
   - Keep tests fast and deterministic: zero `time.sleep` or wall-clock race windows; use fakes, virtual clocks, or `asyncio.Event`.

## Anti-Patterns
- Passing `--allow-skipped` to mask failing or skipped assertions.
- Relaxing assertions or mocking the system under test so the real bug path is never executed.
