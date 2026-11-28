#!/usr/bin/env python3
"""
Automated Scoring Engine for Maintainer Brief Feasibility Study.

Evaluates system outputs against benchmarks/ground_truth/golden_ground_truth.json.
Implements:
- Ground-truth matching: finding["target_item"] == gt["number"] and gt["needs_attention"] is True.
- Safe division guards (e.g. Flask where N=0 yields P=0.0, R=0.0, T5=0.0).
- Dual recall metrics: Standard Recall (R) and Normalized Recall@10 (Recall@10_norm).
- Two operational modes:
  1. Retrieval Mode (Day 3 Automated): calculates P, R, R@10_norm, F1, F1_norm, T5.
  2. Composite Mode (Day 5 Post-Adjudication): incorporates human rater scores (A_bar, EA, UCC)
     to compute the final locked Usefulness Score.
"""

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DEFAULT_GOLDEN_GT_PATH = os.path.join(PROJECT_ROOT, "benchmarks", "ground_truth", "golden_ground_truth.json")


def load_golden_ground_truth(gt_path: str = DEFAULT_GOLDEN_GT_PATH) -> Dict[str, Dict[int, Dict[str, Any]]]:
    """
    Load golden ground truth JSON and index by repository and item number.
    Returns: dict mapping repo_slug -> {item_number -> item_data}
    """
    with open(gt_path, "r") as f:
        gt_list = json.load(f)

    indexed = {}
    for item in gt_list:
        repo = item["repo"]
        num = item["number"]
        if repo not in indexed:
            indexed[repo] = {}
        indexed[repo][num] = item
    return indexed


def evaluate_system_findings(
    findings_report: Dict[str, Any],
    gt_indexed: Dict[str, Dict[int, Dict[str, Any]]],
    adjudication_data: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Evaluate a single system report against ground truth.
    """
    repo = findings_report["repo"]
    top_findings = findings_report.get("top_findings", [])
    repo_gt = gt_indexed.get(repo, {})

    # Ground truth sets
    gt_needs_attention = {num: item for num, item in repo_gt.items() if item.get("needs_attention") is True}
    gt_p1_p2 = {
        num: item for num, item in gt_needs_attention.items()
        if item.get("priority") in ["P1", "P2"] or item.get("adjudicated_priority") in ["P1", "P2"]
    }

    n_findings = len(top_findings)
    total_gt_positives = len(gt_needs_attention)

    # Classify findings
    tp_count = 0
    fp_count = 0
    matched_items = set()

    for f in top_findings:
        target = f.get("target_item")
        if target in gt_needs_attention:
            tp_count += 1
            matched_items.add(target)
        else:
            fp_count += 1

    fn_count = max(0, total_gt_positives - len(matched_items))

    # Metric calculations with zero-division safety
    precision = (tp_count / n_findings) if n_findings > 0 else 0.0
    standard_recall = (tp_count / total_gt_positives) if total_gt_positives > 0 else 0.0
    
    # Normalized Recall@10: min(10, total_gt_positives)
    norm_denom = min(10, total_gt_positives)
    normalized_recall = (tp_count / norm_denom) if norm_denom > 0 else 0.0

    # Standard F1
    if precision + standard_recall > 0:
        f1_score = 2 * (precision * standard_recall) / (precision + standard_recall)
    else:
        f1_score = 0.0

    # Normalized F1
    if precision + normalized_recall > 0:
        f1_norm = 2 * (precision * normalized_recall) / (precision + normalized_recall)
    else:
        f1_norm = 0.0

    # Top-5 Hit Rate (T5)
    top_5 = top_findings[:min(5, n_findings)]
    top_5_positives = sum(1 for f in top_5 if f.get("target_item") in gt_p1_p2)
    top_5_hit_rate = (top_5_positives / len(top_5)) if len(top_5) > 0 else 0.0

    metrics = {
        "repo": repo,
        "total_evaluated_items": findings_report.get("total_evaluated_items", len(repo_gt)),
        "n_findings": n_findings,
        "true_positives": tp_count,
        "false_positives": fp_count,
        "false_negatives": fn_count,
        "ground_truth_positives": total_gt_positives,
        "precision": precision,
        "standard_recall": standard_recall,
        "normalized_recall": normalized_recall,
        "f1_score": f1_score,
        "f1_norm": f1_norm,
        "top_5_hit_rate": top_5_hit_rate,
        "actionability": None,
        "evidence_accuracy": None,
        "unsupported_critical_claims": 0,
        "usefulness_score": None
    }

    # If adjudication data provided, compute final composite score
    if adjudication_data and repo in adjudication_data:
        adj = adjudication_data[repo]
        a_bar = adj.get("mean_actionability", 1.0)
        ea = adj.get("evidence_accuracy", 1.0)
        ucc = adj.get("unsupported_critical_claims", 0)

        usefulness = max(
            0.0,
            35.0 * f1_score + 25.0 * top_5_hit_rate + 20.0 * (a_bar / 2.0) + 20.0 * ea - 10.0 * ucc
        )
        metrics["actionability"] = a_bar
        metrics["evidence_accuracy"] = ea
        metrics["unsupported_critical_claims"] = ucc
        metrics["usefulness_score"] = usefulness

    return metrics


def format_markdown_table(results: List[Dict[str, Any]], system_name: str) -> str:
    """Format evaluation metrics as a Markdown table."""
    lines = [
        f"### Performance Metrics: `{system_name}`",
        "",
        r"| Repository | Findings ($N$) | $TP$ | $FP$ | Precision ($P$) | Standard Recall ($R$) | Normalized Recall ($\text{Recall@10}_{\text{norm}}$) | $F_1$ Score | $\text{F1}_{\text{norm}}$ | Top-5 Hit ($T_5$) | Usefulness Score |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    ]

    for m in results:
        repo = m["repo"]
        n = m["n_findings"]
        tp = m["true_positives"]
        fp = m["false_positives"]
        p = f"{m['precision']:.4f}"
        r = f"{m['standard_recall']:.4f}"
        r10 = f"{m['normalized_recall']:.4f}"
        f1 = f"{m['f1_score']:.4f}"
        f1n = f"{m['f1_norm']:.4f}"
        t5 = f"{m['top_5_hit_rate']:.4f}"
        usefulness = f"{m['usefulness_score']:.2f}" if m["usefulness_score"] is not None else "Pending Adjudication"

        lines.append(f"| **`{repo}`** | {n} | {tp} | {fp} | {p} | {r} | {r10} | {f1} | {f1n} | {t5} | {usefulness} |")

    return "\n".join(lines)


def main(argv: Optional[List[str]] = None):
    parser = argparse.ArgumentParser(description="Automated scoring engine for Maintainer Brief feasibility study")
    parser.add_argument("--system", choices=["s0", "s2", "all"], default="all", help="System to evaluate")
    parser.add_argument("--finding-files", nargs="*", help="Explicit finding files to evaluate")
    parser.add_argument("--gt-file", default=DEFAULT_GOLDEN_GT_PATH, help="Path to golden_ground_truth.json")
    parser.add_argument("--composite", action="store_true", help="Run in Composite Mode with human adjudication scores")
    parser.add_argument("--adjudication-file", help="Path to adjudication scores JSON for composite evaluation")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    args = parser.parse_args(argv)

    gt_indexed = load_golden_ground_truth(args.gt_file)

    adjudication_data = None
    if args.composite and args.adjudication_file:
        with open(args.adjudication_file, "r") as f:
            adjudication_data = json.load(f)

    # Determine files to evaluate
    targets = []
    if args.finding_files:
        targets.extend(args.finding_files)
    else:
        results_root = os.path.join(PROJECT_ROOT, "benchmarks", "results")
        if args.system in ["s0", "all"]:
            s0_dir = os.path.join(results_root, "s0")
            if os.path.isdir(s0_dir):
                targets.extend([
                    os.path.join(s0_dir, f) for f in os.listdir(s0_dir)
                    if f.endswith("_s0.json")
                ])
        if args.system in ["s2", "all"]:
            s2_dir = os.path.join(results_root, "s2")
            if os.path.isdir(s2_dir):
                targets.extend([
                    os.path.join(s2_dir, f) for f in os.listdir(s2_dir)
                    if f.endswith("_s2.json")
                ])

    if not targets:
        print("No target finding JSON files found to evaluate.", file=sys.stderr)
        sys.exit(1)

    grouped_results: Dict[str, List[Dict[str, Any]]] = {}

    for filepath in sorted(targets):
        with open(filepath, "r") as f:
            report_data = json.load(f)
        sys_name = report_data.get("system", "unknown_system")
        eval_res = evaluate_system_findings(report_data, gt_indexed, adjudication_data)
        if sys_name not in grouped_results:
            grouped_results[sys_name] = []
        grouped_results[sys_name].append(eval_res)

    if args.json:
        print(json.dumps(grouped_results, indent=2))
    else:
        for sys_name, results in grouped_results.items():
            print(format_markdown_table(results, sys_name))
            print()


if __name__ == "__main__":
    main()
