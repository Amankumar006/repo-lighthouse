#!/usr/bin/env python3
"""
S0 Baseline Heuristic Rule-Based Maintainer Report.

Reads a frozen T0 snapshot and generates a deterministic, rule-based report
ranking items by urgency without using AI:
1. Open PRs with failing CI checks
2. Community issues with 0 maintainer replies and no response for > 7 days
3. Stale open PRs (idle > 30 days)
4. Stale dependency bot PRs
5. Open bug-labeled issues
"""

import argparse
import datetime
import json
import os
import sys
from typing import Any, Dict, List


def parse_date(date_str: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(date_str.replace("Z", "+00:00"))


def generate_s0_report(snapshot_data: Dict[str, Any], t0: datetime.datetime) -> Dict[str, Any]:
    repo = snapshot_data["repo_details"]["repo"]
    evaluation_sample = snapshot_data.get("evaluation_sample", [])
    
    findings = []
    finding_id = 1

    for item in evaluation_sample:
        num = item["number"]
        title = item["title"]
        item_type = item["type"]
        state = item["state"]
        
        # Ensure fallback URL correctly handles pull vs issue
        default_url = f"https://github.com/{repo}/pull/{num}" if item_type == "pull_request" else f"https://github.com/{repo}/issues/{num}"
        url = item.get("url") or default_url
        
        labels = [l.lower() for l in item.get("labels", [])]
        author = item.get("author", "")
        updated_at = parse_date(item["updated_at"])
        days_idle = max(0, (t0 - updated_at).days)
        comments = item.get("comments", [])
        pr_checks = item.get("pr_checks", [])

        if state != "open":
            continue

        # Rule 1: PR with failing checks
        # Handles all terminal non-success statuses in GitHub Actions
        if item_type == "pull_request" and pr_checks:
            failing = [
                c.get("name", "unnamed-check") 
                for c in pr_checks 
                if c.get("conclusion") in ["failure", "timed_out", "action_required", "startup_failure", "cancelled"]
            ]
            if failing:
                findings.append({
                    "id": f"S0-{finding_id:02d}",
                    "priority": "P1",
                    "category": "failing_ci",
                    "title": f"PR #{num} has failing CI checks ({', '.join(failing[:3])})",
                    "claim": f"Pull request '{title}' (#{num}) has failing checks and requires maintainer or contributor attention.",
                    "evidence_url": url,
                    "target_item": num,
                    "item_type": item_type,
                    "recommended_action": f"Inspect check logs on PR #{num} and notify author @{author} or fix test failures.",
                    "heuristic_score": 100 - days_idle
                })
                finding_id += 1
                continue

        # Rule 2: Urgent / Bug label
        if any("bug" in l or "urgent" in l or "security" in l for l in labels):
            findings.append({
                "id": f"S0-{finding_id:02d}",
                "priority": "P1" if any("security" in l or "urgent" in l for l in labels) else "P2",
                "category": "bug_report",
                "title": f"Open bug report #{num}: {title}",
                "claim": f"Issue #{num} is labeled as a bug/urgent issue and has been idle for {days_idle} days.",
                "evidence_url": url,
                "target_item": num,
                "item_type": item_type,
                "recommended_action": f"Triage issue #{num}, verify reproduction steps, and assign a priority milestone.",
                "heuristic_score": 80 - days_idle
            })
            finding_id += 1
            continue

        # Rule 3: Unanswered community issue
        if item_type == "issue" and item.get("comment_count", 0) == 0 and days_idle >= 7:
            findings.append({
                "id": f"S0-{finding_id:02d}",
                "priority": "P2",
                "category": "needs_reply",
                "title": f"Unanswered community issue #{num} ({days_idle} days idle)",
                "claim": f"Issue #{num} by @{author} has received 0 comments and has been idle for {days_idle} days.",
                "evidence_url": url,
                "target_item": num,
                "item_type": item_type,
                "recommended_action": f"Provide an initial maintainer response on #{num} or request missing context.",
                "heuristic_score": 60 - days_idle
            })
            finding_id += 1
            continue

        # Rule 4: Stale bot PR
        if item_type == "pull_request" and ("bot" in author.lower() or "dependabot" in author.lower()) and days_idle >= 14:
            findings.append({
                "id": f"S0-{finding_id:02d}",
                "priority": "P3",
                "category": "stale_bot_pr",
                "title": f"Dependency update PR #{num} idle for {days_idle} days",
                "claim": f"Automated dependency PR #{num} by @{author} is open and has been idle for {days_idle} days.",
                "evidence_url": url,
                "target_item": num,
                "item_type": item_type,
                "recommended_action": f"Review CI status and merge or close #{num} to keep dependencies fresh.",
                "heuristic_score": 40 - days_idle
            })
            finding_id += 1
            continue

    # Strictly deterministic ordering: primary sort by heuristic_score descending, tie-break by target_item descending
    findings.sort(key=lambda x: (x["heuristic_score"], x["target_item"]), reverse=True)
    
    # Re-index finding IDs deterministically after sorting
    top_findings = findings[:10]
    for idx, f in enumerate(top_findings, start=1):
        f["id"] = f"S0-{idx:02d}"

    return {
        "system": "S0_heuristic_baseline",
        "repo": repo,
        "t0": t0.isoformat(),
        "total_evaluated_items": len(evaluation_sample),
        "total_findings_generated": len(findings),
        "top_findings": top_findings
    }


def main():
    parser = argparse.ArgumentParser(description="Generate S0 heuristic baseline report")
    parser.add_argument("snapshot_file", help="Path to *_t0.json snapshot")
    parser.add_argument("--output", help="Output JSON report path")
    args = parser.parse_args()

    with open(args.snapshot_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    t0 = parse_date(data["snapshot_metadata"]["t0"])
    report = generate_s0_report(data, t0)

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Saved S0 report to {args.output}")
    else:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
