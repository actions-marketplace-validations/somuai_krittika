---
name: krittika-scout
description: >-
  Deterministic, competition-aware OSS issue scout. Screens author open-PR caps,
  competing PR cross-references, repro/traceback signals, and krittika-gate
  check-repo before cloning.
---

# `/krittika-scout` — Competition-Aware Issue Scout

Never waste time cloning repos or writing fixes for dead-end issues:

1. **Run `krittika scout`:**
   ```bash
   krittika scout --repos owner/repo1 owner/repo2 --author <github_user> --limit 10
   ```
   (Pass `--allow-gpu` only when GPU/CUDA hardware is actually available.)
2. **Hard Disqualifiers Enforced Automatically:**
   - Author already at `--max-open-prs-per-author` (default `2`).
   - Issue already assigned or has competing PR links / claim comments.
   - Pure question without reproducible traceback/code snippet.
   - `krittika-gate check-repo --repo <owner/name> --issue <N>` returns `BLOCK` or `ESCALATE_MANUAL_REVIEW`.
   - `CONTRIBUTING.md` / `docs/contributing.md` bans external contributions (e.g., `pydantic/pydantic` or `krittika guidelines` exits `2`).
3. **Read Contributing Guidelines First:**
   - Immediately after cloning/checking out, run `krittika guidelines --repo-dir . --include-snippets` and read `CONTRIBUTING.md`, `AGENTS.md`, and `.github/PULL_REQUEST_TEMPLATE.md` before writing any code.
3. **L6 Viability & Resource Triage:**
   - Disqualify issues requiring unavailable infra (distributed clusters, paid external APIs) or multi-GB fixtures that cannot run deterministically in local CI.
   - Prioritize issues with self-contained unit/integration repros where latency, memory, and correctness can be proven locally in under 30 seconds.
4. **Rank & Hand Off:** Pick top-scored `ALLOW` issues (`score >= 45`) and hand off to `krittika-architect` + `krittika prove`.

## Anti-Patterns
- Cloning a repository before `krittika-gate check-repo` returns `ALLOW`.
- Investing in issues with active linked PRs or vague feature requests lacking a failing repro.
