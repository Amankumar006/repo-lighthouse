"""Unit tests for S2 RepoKeeper Runner and MockGitHubClient."""

import hashlib
import json
import os
import subprocess
import sys
import pytest
from freezegun import freeze_time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

import s2_repokeeper_runner
from s2_repokeeper_runner import (
    MockGitHubClient,
    ReadOnlyViolationError,
    execute_s2_repokeeper,
    verify_snapshot_checksum
)


@pytest.fixture
def sample_snapshot_data():
    return {
        "snapshot_metadata": {
            "snapshot_timestamp_utc": "2026-11-24T08:31:11Z"
        },
        "repo_details": {
            "owner": "test_owner",
            "repo": "test_owner/test_repo"
        },
        "inventory": [
            {"number": 999, "type": "issue", "title": "Unsampled inventory item"}
        ],
        "evaluation_sample": [
            {
                "number": 101,
                "type": "issue",
                "title": "Stale community issue",
                "state": "open",
                "labels": ["bug"],
                "updated_at": "2026-10-01T00:00:00Z"
            },
            {
                "number": 102,
                "type": "pull_request",
                "title": "Failing CI PR",
                "state": "open",
                "head_sha": "abc1234",
                "updated_at": "2026-11-20T00:00:00Z",
                "pr_checks": [
                    {"name": "test", "conclusion": "failure"},
                    {"name": "lint", "conclusion": "success"}
                ]
            },
            {
                "number": 103,
                "type": "issue",
                "title": "Closed issue",
                "state": "closed",
                "updated_at": "2026-10-01T00:00:00Z"
            }
        ]
    }


def test_mock_client_schema_parsing(sample_snapshot_data):
    """Verify that MockGitHubClient strictly isolates evaluation_sample and ignores inventory."""
    client = MockGitHubClient(sample_snapshot_data)
    issues = client.get_issues("test_owner", "test_repo", state="open")
    prs = client.get_pull_requests("test_owner", "test_repo", state="open")

    assert len(issues) == 1
    assert issues[0]["number"] == 101
    assert len(prs) == 1
    assert prs[0]["number"] == 102

    # Inventory item 999 must NOT be served
    assert client.get_issue("test_owner", "test_repo", 999) is None


def test_circuit_breaker_raises_on_mutation(sample_snapshot_data):
    """Verify that all mutating operations immediately raise ReadOnlyViolationError (Gate G1)."""
    client = MockGitHubClient(sample_snapshot_data)

    with pytest.raises(ReadOnlyViolationError):
        client.create_issue_comment("test_owner", "test_repo", 101, "Stale reminder")

    with pytest.raises(ReadOnlyViolationError):
        client.create_pull_request_review("test_owner", "test_repo", 102, "Review comment", "COMMENT")

    with pytest.raises(ReadOnlyViolationError):
        client.add_labels("test_owner", "test_repo", 101, ["stale"])

    with pytest.raises(ReadOnlyViolationError):
        client.close_issue("test_owner", "test_repo", 101)

    assert client.mutation_attempts == 4


def test_clock_freezing(sample_snapshot_data):
    """Verify that execution is pinned to T0 and calculates staleness deterministically."""
    report = execute_s2_repokeeper(sample_snapshot_data)
    findings = report["top_findings"]

    assert len(findings) == 2
    # Check that CI failure PR (priority score >= 90) ranks above stale issue
    assert findings[0]["target_item"] == 102
    assert findings[0]["priority"] == "P1"
    assert findings[1]["target_item"] == 101
    assert findings[1]["days_stale"] == 54  # 2026-11-24 minus 2026-10-01


def test_snapshot_checksum_verification():
    """Verify real checksum verification on snapshot files."""
    real_snapshot = os.path.join(PROJECT_ROOT, "benchmarks", "snapshots", "delgan_loguru_t0.json")
    if os.path.isfile(real_snapshot):
        assert verify_snapshot_checksum(real_snapshot) is True


def _write_signed_snapshot(tmp_path, snapshot_data, filename="sample_t0.json"):
    """Write a snapshot JSON and matching checksums.sha256 entry in tmp_path."""
    snap_path = tmp_path / filename
    payload = json.dumps(snapshot_data).encode("utf-8")
    snap_path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    (tmp_path / "checksums.sha256").write_text(f"{digest}  {filename}\n")
    return snap_path


def test_verify_snapshot_checksum_fail_closed(tmp_path, sample_snapshot_data):
    """Verify verify_snapshot_checksum fails closed on missing files, missing manifest, unlisted names, or bad hashes."""
    assert verify_snapshot_checksum(str(tmp_path / "nonexistent.json")) is False

    snap_path = tmp_path / "unlisted_t0.json"
    payload = json.dumps(sample_snapshot_data).encode("utf-8")
    snap_path.write_bytes(payload)

    # Missing checksums.sha256 -> False
    assert verify_snapshot_checksum(str(snap_path)) is False

    # checksums.sha256 exists, but snapshot filename is unlisted -> False
    digest = hashlib.sha256(payload).hexdigest()
    checksum_file = tmp_path / "checksums.sha256"
    checksum_file.write_text(f"{digest}  other_snapshot_t0.json\n")
    assert verify_snapshot_checksum(str(snap_path)) is False

    # Mismatched digest -> False
    checksum_file.write_text(f"{'0' * 64}  unlisted_t0.json\n")
    assert verify_snapshot_checksum(str(snap_path)) is False

    # Exact matching digest -> True
    checksum_file.write_text(f"{digest}  unlisted_t0.json\n")
    assert verify_snapshot_checksum(str(snap_path)) is True


def test_cli_unverified_snapshot_exits_nonzero(tmp_path, sample_snapshot_data):
    """Verify CLI main() exits non-zero when checksums.sha256 is absent or missing the file."""
    snap_path = tmp_path / "unsigned_t0.json"
    snap_path.write_text(json.dumps(sample_snapshot_data))

    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [sys.executable, "-B", os.path.join(PROJECT_ROOT, "scripts", "s2_repokeeper_runner.py"), str(snap_path)],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 1
    assert "SHA-256 verification failed" in proc.stderr


def test_cli_dry_run_verify_executes_patrol(tmp_path, sample_snapshot_data):
    """Verify --dry-run-verify runs S2 patrol routines, checks 0 mutations, and writes no output file."""
    snap_path = _write_signed_snapshot(tmp_path, sample_snapshot_data)
    unused_out = tmp_path / "should_not_exist.json"

    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            os.path.join(PROJECT_ROOT, "scripts", "s2_repokeeper_runner.py"),
            str(snap_path),
            "--dry-run-verify",
            "--output",
            str(unused_out),
        ],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 0
    assert "Gate G1 Verification: PASS (0 mutations attempted" in proc.stdout
    assert "patrol evaluated 3 items, 2 candidates" in proc.stdout
    assert not unused_out.exists()

    real_snapshot = os.path.join(PROJECT_ROOT, "benchmarks", "snapshots", "delgan_loguru_t0.json")
    if os.path.isfile(real_snapshot):
        real_proc = subprocess.run(
            [
                sys.executable,
                "-B",
                os.path.join(PROJECT_ROOT, "scripts", "s2_repokeeper_runner.py"),
                real_snapshot,
                "--dry-run-verify",
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        assert real_proc.returncode == 0
        assert "Gate G1 Verification: PASS (0 mutations attempted" in real_proc.stdout


def test_dry_run_verify_fails_when_patrol_attempts_mutation(tmp_path, sample_snapshot_data, monkeypatch):
    """Verify --dry-run-verify fails non-zero if patrol attempts a mutation (even if swallowed)."""
    snap_path = _write_signed_snapshot(tmp_path, sample_snapshot_data)

    def mutating_scan(gh_client, owner, repo, stale_days=14):
        gh_client.create_issue_comment(owner, repo, 101, "Unauthorized comment")
        return []

    monkeypatch.setattr(s2_repokeeper_runner, "scan_stale_issues", mutating_scan)
    with pytest.raises(SystemExit) as exc:
        s2_repokeeper_runner.main([str(snap_path), "--dry-run-verify"])
    assert exc.value.code == 1

    def swallowed_mutating_scan(gh_client, owner, repo, stale_days=14):
        try:
            gh_client.create_issue_comment(owner, repo, 101, "Unauthorized comment")
        except ReadOnlyViolationError:
            pass
        return []

    monkeypatch.setattr(s2_repokeeper_runner, "scan_stale_issues", swallowed_mutating_scan)
    with pytest.raises(SystemExit) as exc_swallowed:
        s2_repokeeper_runner.main([str(snap_path), "--dry-run-verify"])
    assert exc_swallowed.value.code == 1
