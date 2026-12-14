"""Deterministic repository contributing-guidelines and PR-policy inspector."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List

GUIDELINE_CANDIDATES = (
    "CONTRIBUTING.md",
    ".github/CONTRIBUTING.md",
    "docs/contributing.md",
    "AGENTS.md",
    "CLAUDE.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/pull_request_template.md",
)

_BAN_PATTERNS = (
    re.compile(r"does not accept external contributions", re.IGNORECASE),
    re.compile(r"not accepting external (?:contributions|pull requests|prs)", re.IGNORECASE),
    re.compile(r"no external (?:contributions|pull requests|prs)", re.IGNORECASE),
)

_ASSIGNMENT_PATTERNS = (
    re.compile(r"must be assigned", re.IGNORECASE),
    re.compile(r"do not open a pr without (?:being assigned|approval)", re.IGNORECASE),
)

_CLA_PATTERNS = (
    re.compile(r"\bcla\b", re.IGNORECASE),
    re.compile(r"contributor license agreement", re.IGNORECASE),
)


def check_guideline_text(text: str) -> Dict[str, Any]:
    """Inspect contributing-guideline text for external-PR bans and key requirements."""
    blockers: List[str] = []
    warnings: List[str] = []
    for pat in _BAN_PATTERNS:
        m = pat.search(text)
        if m:
            blockers.append(f"external_contributions_disabled: matched {m.group(0)!r}")
            break
    for pat in _ASSIGNMENT_PATTERNS:
        m = pat.search(text)
        if m:
            warnings.append(f"assignment_policy: matched {m.group(0)!r}")
            break
    for pat in _CLA_PATTERNS:
        if pat.search(text):
            warnings.append("cla_required")
            break
    return {"eligible": len(blockers) == 0, "blockers": blockers, "warnings": warnings}


def inspect_repo_guidelines(repo_dir: Path) -> Dict[str, Any]:
    """Locate and inspect local contributing guidelines, AGENTS.md, and PR templates."""
    resolved = repo_dir.resolve()
    found_files: List[str] = []
    blockers: List[str] = []
    warnings: List[str] = []
    snippets: Dict[str, str] = {}

    for rel in GUIDELINE_CANDIDATES:
        candidate = resolved / rel
        if candidate.is_file():
            found_files.append(rel)
            text = candidate.read_text(encoding="utf-8", errors="replace")
            snippets[rel] = text[:1200]
            res = check_guideline_text(text)
            for b in res["blockers"]:
                blockers.append(f"{rel}: {b}")
            for w in res["warnings"]:
                warnings.append(f"{rel}: {w}")

    return {
        "repo_dir": str(resolved),
        "eligible": len(blockers) == 0,
        "found_files": found_files,
        "blockers": blockers,
        "warnings": warnings,
        "snippets": snippets,
    }


def run_guidelines(args: argparse.Namespace) -> int:
    """CLI handler for `krittika guidelines`."""
    res = inspect_repo_guidelines(args.repo_dir)
    if not args.include_snippets:
        res = {k: v for k, v in res.items() if k != "snippets"}
    print(json.dumps(res, indent=2))
    return 0 if res["eligible"] else 2
