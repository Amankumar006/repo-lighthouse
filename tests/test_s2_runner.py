"""Unit tests for S2 RepoKeeper Runner and MockGitHubClient."""

import os
import sys
import pytest
from freezegun import freeze_time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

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
