"""Tests for deterministic contributing-guidelines and external-PR ban detection."""

from __future__ import annotations

import json
from pathlib import Path

from krittika.cli import main
from krittika.guidelines import inspect_repo_guidelines
from krittika.scout import scout_repos


def test_guidelines_blocks_external_contribution_ban_including_symlink(tmp_path: Path, capsys) -> None:
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "contributing.md").write_text(
        "# Contributing\n\nPydantic does not accept external contributions.\n",
        encoding="utf-8",
    )
    (tmp_path / "CONTRIBUTING.md").symlink_to(docs_dir / "contributing.md")

    res = inspect_repo_guidelines(tmp_path)
    assert res["eligible"] is False
    assert any("external_contributions_disabled" in b for b in res["blockers"])

    rc = main(["guidelines", "--repo-dir", str(tmp_path)])
    assert rc == 2
    out = json.loads(capsys.readouterr().out)
    assert out["eligible"] is False


def test_guidelines_allows_open_repo_and_scout_skips_banned_repo(tmp_path: Path, capsys) -> None:
    (tmp_path / "CONTRIBUTING.md").write_text(
        "Please open an issue first and follow pytest conventions.\n",
        encoding="utf-8",
    )
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github" / "PULL_REQUEST_TEMPLATE.md").write_text("## Summary\n", encoding="utf-8")

    rc = main(["guidelines", "--repo-dir", str(tmp_path), "--include-snippets"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["eligible"] is True
    assert "CONTRIBUTING.md" in out["found_files"]
    assert ".github/PULL_REQUEST_TEMPLATE.md" in out["found_files"]

    scout_res = scout_repos(["pydantic/pydantic"], run_gate=False)
    assert scout_res["skipped_repos"] == [
        {"repo": "pydantic/pydantic", "reason": "external_contributions_disabled"}
    ]
