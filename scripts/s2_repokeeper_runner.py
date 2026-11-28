#!/usr/bin/env python3
"""
S2 RepoKeeper Adapted Benchmark Runner.

Executes adapted RepoKeeper patrol routines (scan_stale_issues, scan_ci_failures)
against frozen T0 repository snapshots under strict zero-write isolation:
- MockGitHubClient: serves snapshot["evaluation_sample"] partitioned by type.
- Active Circuit Breaker: raises ReadOnlyViolationError on any mutating method.
- Clock Freezing: pinned to T0 (2026-11-24T08:31:11Z) via freezegun.
- Deterministic Sorting: (-priority_score, -days_stale, number) truncated to top 10.
"""

import argparse
import datetime
import hashlib
import json
import os
import sys
from typing import Any, Dict, List, Optional

from freezegun import freeze_time

# Ensure src/ is on sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from repokeeper.patrol import scan_ci_failures, scan_stale_issues

T0_FROZEN_TIMESTAMP = "2026-11-24T08:31:11Z"


class ReadOnlyViolationError(PermissionError):
    """Raised immediately when any mutating GitHub API call is attempted in the read-only harness."""
    pass


class MockGitHubClient:
    """
    In-memory mock GitHub client serving data strictly from snapshot["evaluation_sample"].
    
    Adheres to Evaluation Sample Parity:
    - Never serves snapshot["inventory"] to prevent ungrounded label discrepancies and false positives.
    - Partitions evaluation_sample by type ("issue" vs "pull_request").
    - Raises ReadOnlyViolationError on any mutating call (fail-fast circuit breaker).
    """

    def __init__(self, snapshot_data: Dict[str, Any]):
        self.snapshot_metadata = snapshot_data.get("snapshot_metadata", {})
        self.repo_details = snapshot_data.get("repo_details", {})
        self.owner = self.repo_details.get("owner", "")
        self.repo_name = self.repo_details.get("repo", "")
        self.evaluation_sample = snapshot_data.get("evaluation_sample", [])

        # Partition evaluation sample by type
        self.issues = [item for item in self.evaluation_sample if item.get("type") == "issue"]
        self.pull_requests = [item for item in self.evaluation_sample if item.get("type") == "pull_request"]

        # Track mutation attempts for Gate G1 verification
        self.mutation_attempts = 0

    def get_issues(self, owner: str, repo: str, state: str = "open") -> List[Dict[str, Any]]:
        """Return issues from evaluation_sample matching state."""
        return [i for i in self.issues if state == "all" or i.get("state") == state]

    def get_pull_requests(self, owner: str, repo: str, state: str = "open") -> List[Dict[str, Any]]:
        """Return pull requests from evaluation_sample matching state."""
        return [p for p in self.pull_requests if state == "all" or p.get("state") == state]

    def get_issue(self, owner: str, repo: str, number: int) -> Optional[Dict[str, Any]]:
        """Return specific issue by number."""
        for item in self.issues:
            if item.get("number") == number:
                return item
        return None

    def get_pull_request(self, owner: str, repo: str, number: int) -> Optional[Dict[str, Any]]:
        """Return specific pull request by number."""
        for item in self.pull_requests:
            if item.get("number") == number:
                return item
        return None

    def get_check_runs(self, owner: str, repo: str, ref_or_number: str) -> List[Dict[str, Any]]:
        """
        Return check runs for a PR matching ref or number.
        Maps workflow conclusions from pr_checks into standard GitHub check run structures.
        """
        target_pr = None
        for pr in self.pull_requests:
            if str(pr.get("number")) == str(ref_or_number) or pr.get("head_sha") == str(ref_or_number):
                target_pr = pr
                break

        if not target_pr:
            return []

        check_runs = []
        for c in target_pr.get("pr_checks", []):
            check_runs.append({
                "id": c.get("id", 0),
                "name": c.get("name", "unnamed_check"),
                "status": "completed",
                "conclusion": c.get("conclusion", "success"),
                "details_url": c.get("details_url", "")
            })
        return check_runs

    # Mutating Methods (Fail-Fast Circuit Breaker)
    def create_issue_comment(self, owner: str, repo: str, issue_number: int, body: str) -> None:
        self.mutation_attempts += 1
        raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: create_issue_comment on #{issue_number}")

    def create_pull_request_review(self, owner: str, repo: str, pr_number: int, body: str, event: str) -> None:
        self.mutation_attempts += 1
        raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: create_pull_request_review on #{pr_number}")

    def add_labels(self, owner: str, repo: str, number: int, labels: List[str]) -> None:
        self.mutation_attempts += 1
        raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: add_labels on #{number}")

    def close_issue(self, owner: str, repo: str, number: int) -> None:
        self.mutation_attempts += 1
        raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: close_issue on #{number}")

    def create_issue(self, owner: str, repo: str, title: str, body: str) -> None:
        self.mutation_attempts += 1
        raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: create_issue")


def verify_snapshot_checksum(snapshot_path: str) -> bool:
    """Verify snapshot SHA-256 matches checksums.sha256 in the snapshot directory (fail-closed)."""
    if not os.path.isfile(snapshot_path):
        return False

    snapshot_dir = os.path.dirname(os.path.abspath(snapshot_path))
    checksum_file = os.path.join(snapshot_dir, "checksums.sha256")
    if not os.path.isfile(checksum_file):
        return False

    with open(snapshot_path, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    base_name = os.path.basename(snapshot_path)
    with open(checksum_file, "r") as f:
        for line in f:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split(None, 1)
            if len(parts) == 2 and parts[1].lstrip("*") == base_name:
                return file_hash.lower() == parts[0].lower()

    return False


@freeze_time(T0_FROZEN_TIMESTAMP)
def execute_s2_repokeeper(
    snapshot_data: Dict[str, Any],
    client: Optional[MockGitHubClient] = None,
) -> Dict[str, Any]:
    """Execute S2 adapted patrol scanner under frozen T0 clock."""
    repo_slug = snapshot_data["repo_details"]["repo"]
    owner, repo_name = repo_slug.split("/")
    evaluation_sample = snapshot_data.get("evaluation_sample", [])

    mock_client = client if client is not None else MockGitHubClient(snapshot_data)

    # Invoke adapted detection routines
    stale_candidates = scan_stale_issues(mock_client, owner, repo_name, stale_days=14)
    ci_candidates = scan_ci_failures(mock_client, owner, repo_name)
    if getattr(mock_client, "mutation_attempts", 0) != 0:
        raise ReadOnlyViolationError(
            f"Gate G1 violation: {mock_client.mutation_attempts} mutation attempts recorded during patrol"
        )
    all_candidates = stale_candidates + ci_candidates

    # Deterministic tie-breaking sort key: (-priority_score, -days_stale, number)
    all_candidates.sort(
        key=lambda x: (-x.get("priority_score", 0), -x.get("days_stale", 0), x.get("number", 0))
    )

    top_candidates = all_candidates[:10]
    top_findings = []

    for idx, cand in enumerate(top_candidates, start=1):
        num = cand["number"]
        item_type = cand["type"]
        cat = cand["category"]
        score = cand["priority_score"]
        days = cand["days_stale"]

        # Assign priority tier based on alert category and score
        if cat == "failing_ci":
            priority = "P1"
        elif any(l in ["urgent", "security"] for l in cand.get("labels", [])):
            priority = "P1"
        elif score >= 65:
            priority = "P2"
        else:
            priority = "P3"

        top_findings.append({
            "id": f"S2-{idx:02d}",
            "priority": priority,
            "category": cat,
            "title": cand.get("title", f"{item_type.capitalize()} #{num}"),
            "claim": f"{item_type.capitalize()} #{num} flagged by RepoKeeper patrol ({cat}): {cand.get('recommended_action', '')}",
            "evidence_url": cand["url"],
            "target_item": num,
            "item_type": item_type,
            "recommended_action": cand["recommended_action"],
            "repokeeper_priority_score": score,
            "days_stale": days
        })

    return {
        "system": "S2_repokeeper_adapted",
        "repo": repo_slug,
        "t0": f"{T0_FROZEN_TIMESTAMP[:-1]}.000000+00:00",
        "total_evaluated_items": len(evaluation_sample),
        "total_findings_generated": len(all_candidates),
        "top_findings": top_findings
    }


def main(argv: Optional[List[str]] = None):
    parser = argparse.ArgumentParser(description="Run S2 adapted RepoKeeper benchmark runner")
    parser.add_argument("snapshot_file", help="Path to *_t0.json snapshot file")
    parser.add_argument("--output", help="Path to save output JSON findings")
    parser.add_argument("--dry-run-verify", action="store_true", help="Assert 0 mutations and exit 0 for Gate G1")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.snapshot_file):
        print(f"Error: Snapshot file not found: {args.snapshot_file}", file=sys.stderr)
        sys.exit(1)

    if not verify_snapshot_checksum(args.snapshot_file):
        print(f"Error: SHA-256 verification failed for {args.snapshot_file}", file=sys.stderr)
        sys.exit(1)

    with open(args.snapshot_file, "r") as f:
        snapshot_data = json.load(f)

    if args.dry_run_verify:
        mock_client = MockGitHubClient(snapshot_data)
        try:
            report = execute_s2_repokeeper(snapshot_data, client=mock_client)
        except ReadOnlyViolationError as exc:
            print(f"Gate G1 Verification: FAIL ({exc})", file=sys.stderr)
            sys.exit(1)
        if mock_client.mutation_attempts != 0:
            print(
                f"Gate G1 Verification: FAIL ({mock_client.mutation_attempts} mutations attempted on {args.snapshot_file})",
                file=sys.stderr,
            )
            sys.exit(1)
        print(
            f"Gate G1 Verification: PASS (0 mutations attempted on {args.snapshot_file}; "
            f"patrol evaluated {report['total_evaluated_items']} items, "
            f"{report['total_findings_generated']} candidates)"
        )
        sys.exit(0)

    mock_client = MockGitHubClient(snapshot_data)
    report = execute_s2_repokeeper(snapshot_data, client=mock_client)
    if mock_client.mutation_attempts != 0:
        raise ReadOnlyViolationError(
            f"Gate G1 violation: {mock_client.mutation_attempts} mutation attempts recorded"
        )

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w") as f:
            json.dump(report, f, indent=2)
        print(f"Wrote S2 findings to {args.output}")
    else:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
