"""
Historical replay baselines operating on the Shared Deterministic Input Contract
(`shared_input_digest`): FIFO, LIFO, tunable S0, S0_templated, and tunable S2_adapted.
"""

import copy
from typing import Any, Dict, List, Optional, Tuple

from replay.models import MAINT_ASSOC, is_bot_actor
from replay.reconstructor import parse_ts


DEFAULT_S0_CONFIG: Dict[str, Any] = {
    "ci_weight": 100.0,
    "urgent_weight": 90.0,
    "bug_weight": 80.0,
    "unanswered_weight": 60.0,
    "unanswered_min_days": 7,
    "bot_weight": 40.0,
    "bot_min_days": 14,
    "ready_pr_weight": 0.0,
    "recency_decay_per_day": 1.0,
}

DEFAULT_S2_CONFIG: Dict[str, Any] = {
    "ci_failure_weight": 100.0,
    "stale_weight": 60.0,
    "stale_days_threshold": 30,
    "include_prs_in_stale": False,
    "active_pr_weight": 0.0,
    "recency_decay_per_day": 0.5,
}


def run_fifo(digest: List[Dict[str, Any]], k: int = 10) -> List[int]:
    """Oldest-opened queue: sort by (created_at ASC, number ASC)."""
    ranked = sorted(digest, key=lambda it: (parse_ts(it["created_at"]), int(it["number"])))
    return [int(it["number"]) for it in ranked[:k]]


def run_lifo(digest: List[Dict[str, Any]], k: int = 10) -> List[int]:
    """Most-recently-updated triage stack: sort by (updated_at_at_t0 DESC, created_at DESC, number DESC)."""
    ranked = sorted(
        digest,
        key=lambda it: (parse_ts(it["updated_at_at_t0"]), parse_ts(it["created_at"]), int(it["number"])),
        reverse=True,
    )
    return [int(it["number"]) for it in ranked[:k]]


def _is_bot_item(item: Dict[str, Any]) -> bool:
    author = str(item.get("author") or "")
    return is_bot_actor({"login": author}) or "bot" in author.lower() or "dependabot" in author.lower()


def _unanswered_by_maintainer(item: Dict[str, Any]) -> bool:
    return item.get("days_since_last_maintainer_reply_at_t0") is None


def run_s0(
    digest: List[Dict[str, Any]],
    config: Optional[Dict[str, Any]] = None,
    k: int = 10,
) -> List[Dict[str, Any]]:
    """
    Deterministic heuristic baseline (S0) over `shared_input_digest` with tunable config.
    Returns ranked finding dicts (with `target_item` and `heuristic_score`).
    """
    cfg = dict(DEFAULT_S0_CONFIG)
    if config:
        cfg.update(config)

    findings: List[Dict[str, Any]] = []
    decay = float(cfg["recency_decay_per_day"])

    for item in digest:
        num = int(item["number"])
        itype = item["type"]
        title = item["title_at_t0"]
        labels = [l.lower() for l in (item.get("labels_at_t0") or [])]
        days_idle = int(item.get("days_since_update_at_t0") or 0)
        chk = item.get("pr_checks_summary_at_t0") or {}
        failing = chk.get("failing_names") or []
        failing_cnt = int(chk.get("failing_count") or 0)

        # Rule 1: PR with failing CI
        if itype == "pull_request" and failing_cnt > 0:
            score = float(cfg["ci_weight"]) - decay * days_idle
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P1",
                "category": "failing_ci",
                "title": f"PR #{num} has failing CI checks ({', '.join(failing[:3])})",
                "why_now": f"PR #{num} has {failing_cnt} failing check(s) at cutoff and has been idle {days_idle}d.",
                "recommended_action": f"Inspect failing checks on PR #{num} and follow up with @{item.get('author')}.",
                "evidence_url": item["url"],
                "heuristic_score": score,
            })
            continue

        # Rule 1b (activated if tuned ready_pr_weight > 0): Non-draft ready PR
        if itype == "pull_request" and float(cfg["ready_pr_weight"]) > 0 and not item.get("is_draft_at_t0", False):
            if not _is_bot_item(item):
                score = float(cfg["ready_pr_weight"]) - decay * days_idle
                findings.append({
                    "target_item": num,
                    "item_type": itype,
                    "priority": "P1",
                    "category": "pr_review_needed",
                    "title": f"Ready PR #{num} awaiting review: {title}",
                    "why_now": f"Non-draft PR #{num} by @{item.get('author')} was updated {days_idle}d ago.",
                    "recommended_action": f"Review and triage ready PR #{num}.",
                    "evidence_url": item["url"],
                    "heuristic_score": score,
                })
                continue

        # Rule 2: Urgent / security / bug labels
        is_urgent = any("security" in l or "urgent" in l or "regression" in l for l in labels)
        is_bug = any("bug" in l for l in labels)
        if is_urgent or is_bug:
            base = float(cfg["urgent_weight"] if is_urgent else cfg["bug_weight"])
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P1" if is_urgent else "P2",
                "category": "bug_report",
                "title": f"Open {'urgent ' if is_urgent else ''}bug #{num}: {title}",
                "why_now": f"Labeled bug/urgent with {days_idle}d since last activity at cutoff.",
                "recommended_action": f"Triage #{num} and confirm reproduction or fix.",
                "evidence_url": item["url"],
                "heuristic_score": base - decay * days_idle,
            })
            continue

        # Rule 3: Unanswered community issue
        if (
            itype == "issue"
            and (item.get("total_comment_count_at_t0", 0) == 0 or _unanswered_by_maintainer(item))
            and days_idle >= int(cfg["unanswered_min_days"])
        ):
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P2",
                "category": "needs_reply",
                "title": f"Unanswered issue #{num} ({days_idle}d idle)",
                "why_now": f"Issue #{num} has no maintainer reply after {days_idle}d.",
                "recommended_action": f"Respond to @{item.get('author')} on issue #{num}.",
                "evidence_url": item["url"],
                "heuristic_score": float(cfg["unanswered_weight"]) - decay * days_idle,
            })
            continue

        # Rule 4: Dependency bot PR
        if itype == "pull_request" and _is_bot_item(item) and days_idle >= int(cfg["bot_min_days"]):
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P3",
                "category": "stale_bot_pr",
                "title": f"Dependency PR #{num} idle {days_idle}d",
                "why_now": f"Bot PR #{num} by @{item.get('author')} idle for {days_idle}d.",
                "recommended_action": f"Merge or close bot PR #{num}.",
                "evidence_url": item["url"],
                "heuristic_score": float(cfg["bot_weight"]) - decay * days_idle,
            })

    findings.sort(key=lambda f: (f["heuristic_score"], f["target_item"]), reverse=True)
    return findings[:k]


def run_s0_templated(
    digest: List[Dict[str, Any]],
    repo: str,
    t0_iso: str,
    config: Optional[Dict[str, Any]] = None,
    k: int = 10,
) -> Dict[str, Any]:
    """Secondary ablation `S0_templated`: wraps `S0` items in Maintainer Brief structure."""
    findings = run_s0(digest, config=config, k=k)
    templated = []
    for idx, f in enumerate(findings, start=1):
        templated.append({
            "rank": idx,
            "target_item": f["target_item"],
            "item_type": f["item_type"],
            "priority": f["priority"],
            "category": f["category"],
            "title": f["title"],
            "why_now": f"[Standardized Maintainer Summary] {f['why_now']} Evidence: {f['evidence_url']}",
            "recommended_action": f["recommended_action"],
            "evidence_url": f["evidence_url"],
        })
    return {"system": "S0_templated", "repo": repo, "t0": t0_iso, "top_findings": templated}


def run_s2_adapted(
    digest: List[Dict[str, Any]],
    config: Optional[Dict[str, Any]] = None,
    k: int = 10,
) -> List[Dict[str, Any]]:
    """
    Decoupled RepoKeeper patrol logic (`S2_adapted`) over `shared_input_digest`,
    scanning failing PR checks and stale items with `T_dev`-tunable thresholds.
    """
    cfg = dict(DEFAULT_S2_CONFIG)
    if config:
        cfg.update(config)

    decay = float(cfg["recency_decay_per_day"])
    stale_thresh = int(cfg["stale_days_threshold"])
    include_prs_in_stale = bool(cfg["include_prs_in_stale"])
    active_pr_w = float(cfg["active_pr_weight"])

    findings: List[Dict[str, Any]] = []
    for item in digest:
        num = int(item["number"])
        itype = item["type"]
        days_idle = int(item.get("days_since_update_at_t0") or 0)
        chk = item.get("pr_checks_summary_at_t0") or {}
        failing = int(chk.get("failing_count") or 0)

        # Patrol 1: Failing CI checks on PRs
        if itype == "pull_request" and failing > 0:
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P1",
                "category": "ci_failure",
                "evidence_url": item["url"],
                "score": float(cfg["ci_failure_weight"]) - decay * days_idle,
            })
            continue

        # Patrol 1b: Active non-failing PRs if enabled by Dev tuning
        if itype == "pull_request" and active_pr_w > 0 and not item.get("is_draft_at_t0", False):
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P2",
                "category": "active_pr",
                "evidence_url": item["url"],
                "score": active_pr_w - decay * days_idle,
            })
            continue

        # Patrol 2: Stale items >= threshold
        if (itype == "issue" or include_prs_in_stale) and days_idle >= stale_thresh:
            findings.append({
                "target_item": num,
                "item_type": itype,
                "priority": "P2",
                "category": "stale_patrol",
                "evidence_url": item["url"],
                "score": float(cfg["stale_weight"]) - decay * max(0, days_idle - stale_thresh),
            })

    findings.sort(key=lambda f: (f["score"], f["target_item"]), reverse=True)
    return findings[:k]


def _grid_candidates_s0() -> List[Dict[str, Any]]:
    candidates: List[Dict[str, Any]] = [copy.deepcopy(DEFAULT_S0_CONFIG)]
    for ready_pr_w in (0.0, 75.0, 95.0, 115.0):
        for decay in (0.5, 1.0, 2.5, 5.0):
            for unans_days in (0, 1, 3, 7):
                candidates.append({
                    **DEFAULT_S0_CONFIG,
                    "ready_pr_weight": ready_pr_w,
                    "recency_decay_per_day": decay,
                    "unanswered_min_days": unans_days,
                    "bug_weight": 80.0,
                    "unanswered_weight": 70.0 if ready_pr_w > 0 else 60.0,
                })
    return candidates


def _grid_candidates_s2() -> List[Dict[str, Any]]:
    candidates: List[Dict[str, Any]] = [copy.deepcopy(DEFAULT_S2_CONFIG)]
    for stale_thresh in (0, 3, 7, 14, 30):
        for ci_w in (100.0, 80.0):
            for active_pr_w in (0.0, 70.0, 95.0, 110.0):
                for decay in (0.5, 1.5, 4.0):
                    candidates.append({
                        "ci_failure_weight": ci_w,
                        "stale_weight": 60.0,
                        "stale_days_threshold": stale_thresh,
                        "include_prs_in_stale": False,
                        "active_pr_weight": active_pr_w,
                        "recency_decay_per_day": decay,
                    })
    return candidates


def tune_baseline_on_dev(
    dev_snapshots: List[Dict[str, Any]],
    system_name: str,
) -> Tuple[Dict[str, Any], Dict[str, float]]:
    """Tune S0 or S2_adapted strictly on `T_dev` snapshots maximizing R_norm@10 (+ NDCG@10 tie-break)."""
    from replay.metrics import evaluate_system_across_corpus, extract_eval_targets

    targets = {}
    digests = {}
    for snap in dev_snapshots:
        t = extract_eval_targets(snap, window_days=30)
        key = (t["repo"], t["t0"])
        targets[key] = t
        digests[key] = snap["shared_input_digest"]

    candidates = _grid_candidates_s0() if system_name == "S0" else _grid_candidates_s2()
    best_cfg = candidates[0]
    best_pooled: Dict[str, float] = {}
    best_obj = (-1.0, -1.0)

    for cfg in candidates:
        slates = {}
        for key, digest in digests.items():
            res = run_s0(digest, config=cfg, k=10) if system_name == "S0" else run_s2_adapted(digest, config=cfg, k=10)
            slates[key] = [f["target_item"] for f in res]
        pooled = evaluate_system_across_corpus(targets, slates)["pooled"]
        obj = (pooled["r_norm_tier_a_10"], pooled["ndcg_10"])
        if obj > best_obj:
            best_obj = obj
            best_cfg = cfg
            best_pooled = pooled

    return best_cfg, best_pooled
