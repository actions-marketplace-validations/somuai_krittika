---
name: krittika-unslop
description: >-
  Deterministic AST and regex anti-slop gate for diffs and PRs. Eliminates sleep
  hacks, dead stubs, conversational comments, hot-path slop, and bloated diffs via
  krittika-gate.
---

# `/krittika-unslop` — Zero-Slop Diff & Prose Enforcement

Enforce zero-slop code and factual communication (inspired by `pstack` `unslop` & `no-comments`):

1. **Audit Every Diff Deterministically:**
   ```bash
   git diff origin/main...HEAD > /tmp/pr.diff
   krittika-gate check-diff --diff-file /tmp/pr.diff --repo-dir . --max-files 4 --max-added-lines 150
   ```
2. **Enforce at the Boundary:**
   ```bash
   krittika install-hooks --repo-dir . --base-ref origin/main
   ```
   Blocks unverified or sloppy diffs automatically before `git push`.
3. **L6 Performance & Memory Slop Checks:**
   - Reject `O(n^2)` membership checks (`x in list` inside loops -> use `set`/`dict`), repeated `re.compile` in hot loops, and blocking I/O in `async def`.
   - Reject unbounded `f.read()`/`fetchall()` where streaming is expected, and silent `except Exception: pass` error swallowing.
4. **Zero-Tolerance Code & Prose Rules:**
   - **Code:** No `time.sleep`/`setTimeout` race masks, no `TODO`/`pass` stubs, no speculative fallback branches without a failing test, no redundant "what" comments, and no unrelated edits.
   - **PR & Docs Prose:** Strip AI filler (*"delve"*, *"crucial"*, *"pivotal"*, *"testament"*, *"leverage"*, *"seamless"*); report only directly observed file paths, symbols, and command outputs.

## Anti-Patterns
- Bypassing `.git/hooks/pre-push` with `--no-verify`.
- Leaving dead imports, debug prints, or generic AI summary fluff in PR descriptions.
