"""Scale, latency, index, skip-dir, and onboarding-UX tests for Krittika."""

from __future__ import annotations

import json
import time
from pathlib import Path

from krittika.blast_radius import compute_blast_radius
from krittika.cli import main
from krittika.ledger import KrittikaLedger
from krittika.trace import _iter_python_files


def test_ledger_scale_1000_claims_3000_submissions_and_indexes(tmp_path: Path) -> None:
    db_path = tmp_path / "scale_ledger.db"
    now = 1_700_000_000.0
    day_ago = now - 86400.0
    month_ago = now - 30 * 86400.0

    with KrittikaLedger(db_path) as ledger:
        # Verify expected indexes exist and query plans avoid full table scans.
        reap_plan = ledger._conn.execute(
            "EXPLAIN QUERY PLAN DELETE FROM issue_claims WHERE expires_at <= ?",
            (now,),
        ).fetchall()
        reap_plan_text = " ".join(str(row["detail"]) for row in reap_plan)
        assert "idx_issue_claims_expires_at" in reap_plan_text

        metrics_plan = ledger._conn.execute(
            """
            EXPLAIN QUERY PLAN
            SELECT
                COUNT(*),
                COALESCE(SUM(CASE WHEN submitted_at >= ? THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN outcome = 'merged' THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN outcome = 'closed_unmerged' THEN 1 ELSE 0 END), 0)
            FROM pr_submissions
            WHERE submitted_at >= ?
            """,
            (day_ago, month_ago),
        ).fetchall()
        metrics_plan_text = " ".join(str(row["detail"]) for row in metrics_plan)
        assert "idx_pr_submissions_submitted_outcome" in metrics_plan_text

        # Seed 1,000 claims (500 expired, 500 active) and 3,000 PR submissions deterministically.
        claims_rows = [
            (
                f"org/repo-{i % 20}",
                i + 1,
                f"worker-{i % 8}",
                now - 7200.0,
                (now - 10.0) if i < 500 else (now + 3600.0),
            )
            for i in range(1000)
        ]

        # 3,000 submissions:
        # - 0..499: within 24h (now - 100), outcome='merged' (500)
        # - 500..1499: within 30d but >24h (now - 5*86400), outcome='opened' (1000)
        # - 1500..1999: within 30d but >24h (now - 10*86400), outcome='closed_unmerged' (500)
        # - 2000..2999: older than 30d (now - 45*86400), outcome='merged' (1000)
        sub_rows = []
        for i in range(3000):
            if i < 500:
                ts = now - 100.0
                outcome = "merged"
            elif i < 1500:
                ts = now - 5 * 86400.0
                outcome = "opened"
            elif i < 2000:
                ts = now - 10 * 86400.0
                outcome = "closed_unmerged"
            else:
                ts = now - 45 * 86400.0
                outcome = "merged"
            sub_rows.append((f"org/repo-{i % 25}", i + 1, i + 1000, outcome, ts, ts))

        ledger._conn.execute("BEGIN IMMEDIATE")
        ledger._conn.executemany(
            "INSERT INTO issue_claims (repo, issue_number, worker_id, claimed_at, expires_at) "
            "VALUES (?, ?, ?, ?, ?)",
            claims_rows,
        )
        ledger._conn.executemany(
            """
            INSERT INTO pr_submissions (repo, issue_number, pr_number, outcome, submitted_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            sub_rows,
        )
        ledger._conn.execute("COMMIT")

        t0 = time.perf_counter()
        metrics = ledger.get_metrics(now=now)
        metrics_elapsed = time.perf_counter() - t0

        assert metrics["active_claims"] == 500
        assert metrics["submissions_24h"] == 500
        assert metrics["submissions_30d"] == 2000
        assert metrics["merged_30d"] == 500
        assert metrics["closed_unmerged_30d"] == 500
        assert metrics["merge_rate_30d"] == 0.5
        assert metrics_elapsed < 0.25

        t1 = time.perf_counter()
        reaped = ledger.reap_expired_claims(now=now)
        reap_elapsed = time.perf_counter() - t1

        assert reaped == 500
        assert reap_elapsed < 0.25
        assert ledger.get_metrics(now=now)["active_claims"] == 500


def test_trace_and_blast_radius_skip_venv_and_build_dirs(tmp_path: Path) -> None:
    app = tmp_path / "app.py"
    app.write_text(
        "def target_fn():\n    return 1\n\ndef real_caller():\n    return target_fn()\n", encoding="utf-8"
    )

    for skip_dir in (".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", "pkg.egg-info"):
        d = tmp_path / skip_dir / "nested"
        d.mkdir(parents=True, exist_ok=True)
        (d / "ignored.py").write_text("target_fn()\n", encoding="utf-8")

    found = _iter_python_files(tmp_path)
    assert found == [app]

    blast = compute_blast_radius(tmp_path, symbol="target_fn")
    assert blast["callers_count"] == 1  # call in app.py only
    assert blast["caller_files"] == ["app.py"]


def test_setup_preserves_existing_profile_and_surfaces_feedback_tuning(tmp_path: Path, capsys) -> None:
    db_path = tmp_path / "ledger.db"
    gate = tmp_path / "krittika-gate"
    gate.write_text("#!/usr/bin/env sh\nexit 0\n", encoding="utf-8")
    gate.chmod(0o755)

    assert (
        main(
            [
                "setup",
                "--author",
                "somuai",
                "--max-files",
                "3",
                "--max-added-lines",
                "120",
                "--max-callers",
                "15",
                "--perf-budget",
                "O(1)-memory",
                "--test-cmd",
                "pytest -q",
                "--ledger-db",
                str(db_path),
            ]
        )
        == 0
    )
    capsys.readouterr()

    # Update only --max-files (with and without --merge); all other fields must remain intact.
    assert main(["setup", "--max-files", "2", "--merge", "--ledger-db", str(db_path)]) == 0
    updated = json.loads(capsys.readouterr().out)
    assert updated["profile"] == {
        "author": "somuai",
        "max_files": 2,
        "max_added_lines": 120,
        "max_callers": 15,
        "perf_budget": "O(1)-memory",
        "test_cmd": "pytest -q",
    }

    assert (
        main(
            [
                "feedback",
                "--rating",
                "2",
                "--outcome",
                "revised",
                "--lesson",
                "Keep diff under 100 lines and run ruff",
                "--ledger-db",
                str(db_path),
            ]
        )
        == 0
    )
    capsys.readouterr()

    assert main(["setup", "--show", "--ledger-db", str(db_path)]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["profile"]["author"] == "somuai"
    assert shown["profile"]["max_files"] == 2
    assert shown["feedback_summary"]["avg_rating"] == 2.0
    assert shown["feedback_summary"]["total_feedback"] == 1
    assert any("Keep diff under 100 lines" in s for s in shown["tuning_suggestions"])

    assert main(["doctor", "--gate-bin", str(gate), "--ledger-db", str(db_path)]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert doc["healthy"] is True
    assert doc["feedback_summary"]["avg_rating"] == 2.0
    assert any("Keep diff under 100 lines" in s for s in doc["tuning_suggestions"])
