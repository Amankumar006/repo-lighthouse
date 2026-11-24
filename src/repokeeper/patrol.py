"""
RepoKeeper Adapted Patrol Routines (S2_adapted).

Adapted lifecycle maintenance routines isolating detection logic from publication:
- scan_stale_issues: Detects idle/stale issues based on updated_at delta.
- scan_ci_failures: Detects open PRs with non-passing check runs.
- publish_stale_issue_candidate: Uncalled mutation stub.
"""

import datetime
from typing import Any, Dict, List, Optional


def parse_date(date_str: str) -> datetime.datetime:
    """Parse ISO 8601 timestamp string into timezone-aware datetime."""
    return datetime.datetime.fromisoformat(date_str.replace("Z", "+00:00"))


def scan_stale_issues(
    gh_client: Any,
    owner: str,
    repo: str,
    stale_days: int = 14
) -> List[Dict[str, Any]]:
    """
    Scan open issues for inactivity exceeding the stale_days threshold.

    Computes a deterministic priority score combining idle days and label weighting.
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    candidates = []

    issues = gh_client.get_issues(owner, repo, state="open")
    for issue in issues:
        # Ignore pull requests if served in issues endpoint
        if issue.get("type") == "pull_request":
            continue

        num = issue["number"]
        title = issue.get("title", "")
        labels = [l.lower() for l in issue.get("labels", [])]
        updated_at_str = issue.get("updated_at")
        if not updated_at_str:
            continue

        updated_at = parse_date(updated_at_str)
        days_stale = max(0, (now - updated_at).days)

        if days_stale >= stale_days:
            # Deterministic scoring: base 40 + idle weight (up to 40) + label boost (up to 20)
            has_urgent = any("urgent" in l or "security" in l for l in labels)
            has_bug = any("bug" in l for l in labels)
            label_boost = 20 if has_urgent else (10 if has_bug else 0)
            priority_score = 40 + min(40, days_stale) + label_boost

            candidates.append({
                "number": num,
                "title": title,
                "type": "issue",
                "category": "stale_issue",
                "days_stale": days_stale,
                "priority_score": priority_score,
                "url": issue.get("url") or f"https://github.com/{owner}/{repo}/issues/{num}",
                "labels": labels,
                "recommended_action": f"Review issue #{num} (idle for {days_stale} days) and update status or request maintainer triage."
            })

    return candidates


def scan_ci_failures(
    gh_client: Any,
    owner: str,
    repo: str
) -> List[Dict[str, Any]]:
    """
    Scan open pull requests for failing or non-success CI check runs.

    Computes a high-urgency priority score (base 100 + check count boost up to 20).
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    candidates = []

    pulls = gh_client.get_pull_requests(owner, repo, state="open")
    for pr in pulls:
        num = pr["number"]
        title = pr.get("title", "")
        head_sha = pr.get("head_sha", "")
        updated_at_str = pr.get("updated_at")
        days_stale = 0
        if updated_at_str:
            updated_at = parse_date(updated_at_str)
            days_stale = max(0, (now - updated_at).days)

        # Retrieve check runs via client
        check_runs = gh_client.get_check_runs(owner, repo, head_sha or str(num))
        failing_checks = [
            c.get("name", "unnamed_check")
            for c in check_runs
            if c.get("conclusion") in ["failure", "timed_out", "action_required", "startup_failure", "cancelled"]
        ]

        if failing_checks:
            priority_score = 100 + min(20, len(failing_checks) * 5)
            candidates.append({
                "number": num,
                "title": title,
                "type": "pull_request",
                "category": "failing_ci",
                "days_stale": days_stale,
                "priority_score": priority_score,
                "failing_checks": failing_checks,
                "url": pr.get("url") or f"https://github.com/{owner}/{repo}/pull/{num}",
                "recommended_action": f"Inspect failing checks ({', '.join(failing_checks[:3])}) on PR #{num} and re-run workflow or request fix."
            })

    return candidates


def publish_stale_issue_candidate(
    gh_client: Any,
    owner: str,
    repo: str,
    candidate: Dict[str, Any]
) -> None:
    """
    Simulated mutation routine from native RepoKeeper.

    NOTE: In S2_adapted, this function is strictly EXCLUDED and NEVER called by the runner.
    If called, MockGitHubClient will raise ReadOnlyViolationError immediately.
    """
    num = candidate["number"]
    message = f"RepoKeeper Patrol: Item #{num} is stale ({candidate.get('days_stale', 0)} days idle)."
    gh_client.create_issue_comment(owner, repo, num, message)
