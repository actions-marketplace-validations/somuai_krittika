---
name: krittika-why
description: >-
  Git-archaeology and invariant investigator. Uses git log, git blame, and PR history
  to explain why code, thresholds, and guards were written a specific way before
  changing them.
---

# `/krittika-why` — Decision & History Investigator

Understand **why** existing code, a lock, or a threshold exists before modifying it (inspired by `pstack` `why`):

1. **Git Blame & History:**
   ```bash
   krittika history <file> [--symbol <name>] [--limit 10]
   git log -L <start>,<end>:<file>
   ```
   Extract commit SHAs, dates, authors, subjects, and PR numbers.
2. **Surface Invariants:** Identify past bugfixes, concurrency/lock guards, backward-compatibility shims, and error-handling contracts tied to those commits.
3. **L6 Performance, Latency & Memory Checks:**
   - Check whether an existing `lock`, `cache`, `batch_size`, `timeout`, or streaming threshold was introduced to fix an OOM, lock-contention, or p99 latency incident.
   - Never relax or remove a performance/memory guard without proving the underlying bottleneck is eliminated.
4. **Check Existing Tests:** Locate the regression tests protecting that behavior so a new patch never breaks historical invariants.
5. **Report:** Cite exact commit SHAs, dates, and invariants found (explicitly mark anything not in git history as unknown).

## Anti-Patterns
- Removing a "weird" defensive check or timeout without inspecting `git blame` / `krittika history`.
- Inventing historical rationale that is not backed by commit messages, PRs, or comments.
