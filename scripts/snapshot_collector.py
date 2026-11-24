#!/usr/bin/env python3
"""
Snapshot Collector for Maintainer Brief Feasibility Study (Day 1).

Freezes issues, PRs, comments, check runs, commits, and releases for:
- Delgan/loguru
- fastapi/typer
- pallets/flask

Outputs full JSON snapshots and stratified evaluation subsets (<= 60 items).
"""

import argparse
import datetime
import hashlib
import json
import os
import random
import subprocess
import sys
from typing import Any, Dict, List, Optional


def run_gh_api(endpoint: str, paginate: bool = False, jq: Optional[str] = None) -> Any:
    cmd = ["gh", "api", endpoint]
    if paginate:
        cmd.append("--paginate")
    if jq:
        cmd.extend(["--jq", jq])
    
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        # Some endpoints return 404 for releases if none exist
        if "404" in res.stderr:
            return None
        raise RuntimeError(f"gh api error on {endpoint}: {res.stderr.strip()}")
    
    output = res.stdout.strip()
    if not output:
        return None
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        # If --paginate returned multiple concatenated JSON objects/arrays
        lines = output.splitlines()
        items = []
        for line in lines:
            line = line.strip()
            if line:
                try:
                    parsed = json.loads(line)
                    if isinstance(parsed, list):
                        items.extend(parsed)
                    else:
                        items.append(parsed)
                except Exception:
                    pass
        return items


def get_repo_details(repo: str) -> Dict[str, Any]:
    print(f"Fetching repo details for {repo}...")
    repo_data = run_gh_api(f"repos/{repo}")
    default_branch = repo_data["default_branch"]
    
    commit_data = run_gh_api(f"repos/{repo}/commits/{default_branch}")
    head_sha = commit_data["sha"]
    
    # Latest release
    release_data = run_gh_api(f"repos/{repo}/releases/latest")
    
    # Check runs on head commit
    check_runs = run_gh_api(f"repos/{repo}/commits/{head_sha}/check-runs")
    status_runs = run_gh_api(f"repos/{repo}/commits/{head_sha}/status")
    
    return {
        "repo": repo,
        "name": repo_data["name"],
        "owner": repo_data["owner"]["login"],
        "description": repo_data.get("description"),
        "license": repo_data.get("license", {}).get("spdx_id") if repo_data.get("license") else None,
        "default_branch": default_branch,
        "head_commit": {
            "sha": head_sha,
            "date": commit_data["commit"]["committer"]["date"],
            "message": commit_data["commit"]["message"].split("\n")[0]
        },
        "latest_release": {
            "tag_name": release_data.get("tag_name") if release_data else None,
            "published_at": release_data.get("published_at") if release_data else None,
            "name": release_data.get("name") if release_data else None
        } if release_data else None,
        "ci_status": {
            "total_check_runs": check_runs.get("total_count", 0) if check_runs else 0,
            "conclusions": [cr.get("conclusion") for cr in check_runs.get("check_runs", [])] if check_runs else [],
            "state": status_runs.get("state") if status_runs else None
        }
    }


def fetch_commits_since(repo: str, since_iso: Optional[str]) -> List[Dict[str, Any]]:
    print(f"Fetching commits for {repo}...")
    endpoint = f"repos/{repo}/commits?per_page=50"
    if since_iso:
        endpoint += f"&since={since_iso}"
    commits = run_gh_api(endpoint)
    if not commits or not isinstance(commits, list):
        return []
    
    simplified = []
    for c in commits[:30]:
        simplified.append({
            "sha": c["sha"][:7],
            "full_sha": c["sha"],
            "author": c.get("commit", {}).get("author", {}).get("name"),
            "date": c.get("commit", {}).get("author", {}).get("date"),
            "message": c.get("commit", {}).get("message", "").split("\n")[0]
        })
    return simplified


def fetch_items(repo: str, days_updated: int = 30) -> List[Dict[str, Any]]:
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_updated)
    cutoff_str = cutoff.strftime("%Y-%m-%d")
    print(f"Fetching issues and PRs inventory for {repo} (open or updated >= {cutoff_str})...")

    # Fetch all open issues & PRs (GitHub Issues API returns both; PRs contain 'pull_request' key)
    open_items = run_gh_api(f"repos/{repo}/issues?state=open&per_page=100", paginate=True) or []
    if not isinstance(open_items, list):
        open_items = [open_items]

    # Fetch recently updated closed items
    closed_updated = run_gh_api(f"repos/{repo}/issues?state=closed&since={cutoff.isoformat()}&per_page=100", paginate=True) or []
    if not isinstance(closed_updated, list):
        closed_updated = [closed_updated]

    seen_ids = set()
    combined_items = []

    for item in open_items + closed_updated:
        item_id = item["id"]
        if item_id in seen_ids:
            continue
        seen_ids.add(item_id)
        
        is_pr = "pull_request" in item
        number = item["number"]

        combined_items.append({
            "number": number,
            "title": item["title"],
            "state": item["state"],
            "type": "pull_request" if is_pr else "issue",
            "author": item.get("user", {}).get("login"),
            "author_association": item.get("author_association"),
            "created_at": item.get("created_at"),
            "updated_at": item.get("updated_at"),
            "closed_at": item.get("closed_at"),
            "labels": [lbl["name"] for lbl in item.get("labels", []) if isinstance(lbl, dict)],
            "body": item.get("body"),
            "comment_count": item.get("comments", 0),
            "url": item.get("html_url")
        })

    print(f"Total inventory items for {repo}: {len(combined_items)}")
    return combined_items


def enrich_item(repo: str, item: Dict[str, Any]) -> Dict[str, Any]:
    """Enriches an item with its comments and (if PR) check runs."""
    enriched = dict(item)
    number = item["number"]
    is_pr = item["type"] == "pull_request"

    # Fetch comments
    comments = []
    if item.get("comment_count", 0) > 0:
        raw_comments = run_gh_api(f"repos/{repo}/issues/{number}/comments?per_page=100") or []
        if isinstance(raw_comments, list):
            for cm in raw_comments:
                comments.append({
                    "id": cm.get("id"),
                    "author": cm.get("user", {}).get("login"),
                    "created_at": cm.get("created_at"),
                    "body": cm.get("body")
                })
    enriched["comments"] = comments

    # Fetch PR checks if PR
    pr_checks = []
    if is_pr:
        pr_data = run_gh_api(f"repos/{repo}/pulls/{number}")
        if pr_data and "head" in pr_data and "sha" in pr_data["head"]:
            head_sha = pr_data["head"]["sha"]
            pr_runs = run_gh_api(f"repos/{repo}/commits/{head_sha}/check-runs")
            if pr_runs and "check_runs" in pr_runs:
                for cr in pr_runs["check_runs"]:
                    pr_checks.append({
                        "name": cr.get("name"),
                        "status": cr.get("status"),
                        "conclusion": cr.get("conclusion")
                    })
    enriched["pr_checks"] = pr_checks
    return enriched


def stratify_sample(items: List[Dict[str, Any]], max_sample: int = 60, seed: int = 42) -> List[Dict[str, Any]]:
    """
    Selects a balanced stratified sample of <= 60 items:
    - High priority: security/urgent labels, high comment contention, recent PRs
    - Routine: Dependency updates (bot PRs), standard open issues
    - Ambiguous: Unanswered community issues > 14 days old
    - Controls: Closed/resolved items
    """
    if len(items) <= max_sample:
        return sorted(items, key=lambda x: x["number"])

    random.seed(seed)
    
    urgent_or_bug = []
    bot_prs = []
    open_issues_unanswered = []
    other_open = []
    closed_items = []

    for it in items:
        lbls = [l.lower() for l in it.get("labels", [])]
        is_bot = "dependabot" in (it["author"] or "").lower() or "bot" in (it["author"] or "").lower()
        
        if any(keyword in " ".join(lbls) for keyword in ["bug", "urgent", "security", "critical", "help wanted"]):
            urgent_or_bug.append(it)
        elif it["type"] == "pull_request" and is_bot:
            bot_prs.append(it)
        elif it["state"] == "closed":
            closed_items.append(it)
        elif it["type"] == "issue" and it.get("comment_count", 0) == 0:
            open_issues_unanswered.append(it)
        else:
            other_open.append(it)

    sample = []
    # Include up to 20 urgent/bug items
    alloc_urgent = min(len(urgent_or_bug), 20)
    sample.extend(random.sample(urgent_or_bug, alloc_urgent))
    
    remaining = max_sample - len(sample)
    alloc_bot = min(len(bot_prs), int(remaining * 0.25))
    alloc_unanswered = min(len(open_issues_unanswered), int(remaining * 0.35))
    alloc_closed = min(len(closed_items), int(remaining * 0.20))
    alloc_other = min(len(other_open), remaining - (alloc_bot + alloc_unanswered + alloc_closed))

    sample.extend(random.sample(bot_prs, alloc_bot))
    sample.extend(random.sample(open_issues_unanswered, alloc_unanswered))
    sample.extend(random.sample(closed_items, alloc_closed))
    sample.extend(random.sample(other_open, alloc_other))

    # Fill if still short
    if len(sample) < max_sample:
        pool = [x for x in items if x not in sample]
        sample.extend(random.sample(pool, min(len(pool), max_sample - len(sample))))

    return sorted(sample, key=lambda x: x["number"])


def main():
    parser = argparse.ArgumentParser(description="Collect T0 snapshots for repos")
    parser.add_argument("--output-dir", default="benchmarks/snapshots", help="Output directory")
    parser.add_argument("--sample-size", type=int, default=60, help="Max sample size for Track A")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for sampling")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    
    t0_timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    repos = ["Delgan/loguru", "fastapi/typer", "pallets/flask"]

    master_metadata = {
        "t0_iso": t0_timestamp,
        "seed": args.seed,
        "max_sample_size": args.sample_size,
        "repos": {}
    }

    for repo in repos:
        repo_slug = repo.replace("/", "_").lower()
        details = get_repo_details(repo)
        
        rel_date = details.get("latest_release", {}).get("published_at") if details.get("latest_release") else None
        commits = fetch_commits_since(repo, rel_date)
        items = fetch_items(repo, days_updated=30)
        
        sampled_items_raw = stratify_sample(items, max_sample=args.sample_size, seed=args.seed)
        print(f"Enriching {len(sampled_items_raw)} sampled items with comments & PR checks for {repo}...")
        sampled_items = [enrich_item(repo, it) for it in sampled_items_raw]

        snapshot_payload = {
            "snapshot_metadata": {
                "t0": t0_timestamp,
                "repo": repo,
                "total_items_inventory": len(items),
                "evaluation_sample_size": len(sampled_items),
                "sampling_seed": args.seed
            },
            "repo_details": details,
            "recent_commits_on_default_branch": commits,
            "inventory": items,
            "evaluation_sample": sampled_items
        }

        file_path = os.path.join(args.output_dir, f"{repo_slug}_t0.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(snapshot_payload, f, indent=2)
        
        # Calculate SHA256
        with open(file_path, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()

        print(f"Saved {repo} snapshot to {file_path} (SHA256: {file_hash})")

        master_metadata["repos"][repo] = {
            "file": file_path,
            "sha256": file_hash,
            "inventory_count": len(items),
            "sample_count": len(sampled_items),
            "license": details.get("license"),
            "default_branch": details.get("default_branch"),
            "head_commit": details.get("head_commit")
        }

    meta_file = os.path.join(args.output_dir, "T0_metadata.json")
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(master_metadata, f, indent=2)

    checksum_file = os.path.join(args.output_dir, "checksums.sha256")
    with open(checksum_file, "w", encoding="utf-8") as f:
        for r_name, r_info in master_metadata["repos"].items():
            f.write(f"{r_info['sha256']}  {os.path.basename(r_info['file'])}\n")

    print("\nAll snapshots collected and hashed successfully!")


if __name__ == "__main__":
    main()
