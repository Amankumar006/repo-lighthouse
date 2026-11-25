#!/usr/bin/env python3
"""
CLI Entry Point for Historical Point-in-Time Snapshot Collector & Nov 24 Validator.

Usage:
  # 1. Mandatory Nov 24 differential validation against frozen Day 1 snapshots
  python3 scripts/historical_collector.py --validate-nov24

  # 2. Collect Dev windows (T_dev_1..2) for tuning
  python3 scripts/historical_collector.py --collect-dev

  # 3. Collect Held-Out Eval windows (T_eval_1..6) for 10-repo locked corpus
  python3 scripts/historical_collector.py --collect-eval
"""

import argparse
import hashlib
import json
import os
import sys
from typing import Any, Dict, List

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from replay.collector import reconstruct_snapshot_at_t0
from replay.github_client import ReadOnlyGitHubClient
from replay.models import LOCKED_T_DEV, LOCKED_T_EVAL


def diff_nov24_against_frozen(client: ReadOnlyGitHubClient) -> Dict[str, Any]:
    """
    Reconstruct Delgan/loguru, fastapi/typer, and pallets/flask at exact Day 1 T0
    (2026-11-24T08:31:11.953669+00:00) and diff against frozen benchmarks/snapshots/*_t0.json.
    """
    targets = [
        ("Delgan/loguru", "benchmarks/snapshots/delgan_loguru_t0.json"),
        ("fastapi/typer", "benchmarks/snapshots/fastapi_typer_t0.json"),
        ("pallets/flask", "benchmarks/snapshots/pallets_flask_t0.json"),
    ]
    report: Dict[str, Any] = {"repos": {}, "all_passed": True}

    for repo, snap_path in targets:
        with open(snap_path, "r", encoding="utf-8") as f:
            frozen = json.load(f)

        t0_iso = frozen["snapshot_metadata"]["t0"]
        print(f"Reconstructing {repo} at {t0_iso} for differential validation...")
        reconstructed = reconstruct_snapshot_at_t0(
            client, repo, t0_iso, fetch_checks=True, include_outcomes=False, apply_digest=False
        )

        # Compare against frozen inventory open items
        frozen_open = {x["number"]: x for x in frozen["inventory"] if x["state"] == "open"}
        frozen_sample_open = {x["number"]: x for x in frozen["evaluation_sample"] if x["state"] == "open"}

        recon_all = {
            x["number"]: x
            for x in reconstructed["clean_open_items"] + reconstructed["tainted_excluded_items"]
        }

        missing_from_recon = sorted(set(frozen_open.keys()) - set(recon_all.keys()))
        extra_in_recon = sorted(set(recon_all.keys()) - set(frozen_open.keys()))

        title_mismatches = []
        label_mismatches = []
        type_mismatches = []
        comment_count_mismatches = []
        check_conclusion_mismatches = []

        for num, f_item in frozen_open.items():
            if num not in recon_all:
                continue
            r_item = recon_all[num]
            if r_item["title_at_t0"] != f_item["title"]:
                title_mismatches.append({"number": num, "frozen": f_item["title"], "recon": r_item["title_at_t0"]})
            if sorted(r_item["labels_at_t0"]) != sorted(f_item.get("labels", [])):
                label_mismatches.append({"number": num, "frozen": f_item.get("labels", []), "recon": r_item["labels_at_t0"]})
            if r_item["type"] != f_item["type"]:
                type_mismatches.append({"number": num, "frozen": f_item["type"], "recon": r_item["type"]})

        for num, fs_item in frozen_sample_open.items():
            if num not in recon_all:
                continue
            r_item = recon_all[num]
            # Note: GraphQL comment count excludes deleted or >T0 comments; compare with frozen captured comments
            f_cc = len(fs_item.get("comments", []))
            r_cc = r_item["comment_count_at_t0"]
            if r_cc != f_cc:
                comment_count_mismatches.append({"number": num, "frozen_comments": f_cc, "recon_comments": r_cc})

            if fs_item["type"] == "pull_request":
                f_fail = sorted([c["name"] for c in (fs_item.get("pr_checks") or []) if c.get("conclusion") in ("failure", "timed_out", "action_required")])
                r_fail = sorted([c["name"] for c in (r_item.get("pr_checks_at_t0") or []) if c.get("conclusion") in ("failure", "timed_out", "action_required")])
                if f_fail != r_fail:
                    check_conclusion_mismatches.append({"number": num, "frozen_failing": f_fail, "recon_failing": r_fail})

        head_match = (
            reconstructed["repo_context"]["head_commit_at_t0"]["sha"]
            == frozen["repo_details"]["head_commit"]["sha"]
        )
        rel_f = (frozen["repo_details"].get("latest_release") or {}).get("tag_name")
        rel_r = (reconstructed["repo_context"].get("latest_release_at_t0") or {}).get("tag_name")
        rel_match = (rel_f == rel_r)

        repo_passed = (
            not missing_from_recon
            and not extra_in_recon
            and not title_mismatches
            and not label_mismatches
            and not type_mismatches
            and head_match
            and rel_match
        )
        if not repo_passed:
            report["all_passed"] = False

        report["repos"][repo] = {
            "t0": t0_iso,
            "frozen_open_count": len(frozen_open),
            "reconstructed_open_count": len(recon_all),
            "manifest": reconstructed["snapshot_metadata"]["reconstruction_manifest"],
            "missing_from_recon": missing_from_recon,
            "extra_in_recon": extra_in_recon,
            "title_mismatches": title_mismatches,
            "label_mismatches": label_mismatches,
            "type_mismatches": type_mismatches,
            "comment_count_mismatches": comment_count_mismatches,
            "check_conclusion_mismatches": check_conclusion_mismatches,
            "head_commit_match": head_match,
            "latest_release_match": rel_match,
            "passed": repo_passed,
        }
        print(f"  {repo}: frozen={len(frozen_open)}, recon={len(recon_all)}, missing={missing_from_recon}, extra={extra_in_recon}, passed={repo_passed}")

    return report


def collect_cutoffs(client: ReadOnlyGitHubClient, cutoffs: Dict[str, str], out_dir: str) -> None:
    """Collect frozen historical snapshots and outcome records for a cutoff dictionary."""
    with open("benchmarks/corpus_intake.json", "r", encoding="utf-8") as f:
        corpus = [r["repo"] for r in json.load(f)["locked_corpus"]]

    os.makedirs(out_dir, exist_ok=True)
    summary: Dict[str, Any] = {"cutoffs": cutoffs, "repos": {}}
    check_cache: Dict[Any, Any] = {}

    for repo in corpus:
        repo_slug = repo.replace("/", "_").lower()
        summary["repos"][repo] = {}
        for label, t0_iso in cutoffs.items():
            print(f"Collecting {repo} @ {label} ({t0_iso})...")
            payload = reconstruct_snapshot_at_t0(
                client,
                repo,
                t0_iso,
                fetch_checks=True,
                include_outcomes=True,
                outcome_window_days=30,
                apply_digest=True,
                check_cache=check_cache,
            )
            fname = f"{repo_slug}_{label.lower()}.json"
            fpath = os.path.join(out_dir, fname)
            with open(fpath, "w", encoding="utf-8") as out_f:
                json.dump(payload, out_f, indent=2)
            sha256 = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
            manifest = payload["snapshot_metadata"]["reconstruction_manifest"]
            outcomes = payload["outcomes"]
            summary["repos"][repo][label] = {
                "file": fname,
                "sha256": sha256,
                "manifest": manifest,
                "tier_a_clean_count": len(outcomes["tier_a_acted_numbers"]),
                "tier_b_only_count": len(outcomes["tier_b_only_numbers"]),
                "tier_a_tainted_count": outcomes["tainted_excluded_count"],
            }
            print(
                f"  Saved {fname}: open={manifest['open_at_t0_total']} "
                f"(exact={manifest['exact_count']}, recon={manifest['reconstructed_count']}, taint={manifest['tainted_excluded_count']}), "
                f"TierA={len(outcomes['tier_a_acted_numbers'])}"
            )

    with open(os.path.join(out_dir, "collection_manifest.json"), "w", encoding="utf-8") as mf:
        json.dump(summary, mf, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Historical Replay Point-in-Time Collector")
    parser.add_argument("--validate-nov24", action="store_true", help="Reconstruct Nov 24 T0 and diff against frozen snapshots")
    parser.add_argument("--collect-dev", action="store_true", help="Collect T_dev_1..2 snapshots")
    parser.add_argument("--collect-eval", action="store_true", help="Collect locked T_eval_1..6 snapshots")
    args = parser.parse_args()

    client = ReadOnlyGitHubClient()

    if args.validate_nov24:
        report = diff_nov24_against_frozen(client)
        os.makedirs("benchmarks/research", exist_ok=True)
        out_json = "benchmarks/research/nov24_reconstruction_diff.json"
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"Saved differential validation report to {out_json}. All passed: {report['all_passed']}")
        sys.exit(0 if report["all_passed"] else 1)

    if args.collect_dev:
        collect_cutoffs(client, LOCKED_T_DEV, "benchmarks/replay_dev")

    if args.collect_eval:
        collect_cutoffs(client, LOCKED_T_EVAL, "benchmarks/replay_eval")


if __name__ == "__main__":
    main()
