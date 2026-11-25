"""
S4_deterministic: Feature-based triage ranker without LLM synthesis (`T_dev`-tunable).
Used both as S4's structured triage backbone and as the primary non-LLM ablation baseline.
"""

import copy
import math
from typing import Any, Dict, List, Optional, Tuple

from replay.models import MAINT_ASSOC, is_bot_actor


DEFAULT_S4_DET_WEIGHTS: Dict[str, float] = {
    "recency_inv": 40.0,
    "fresh_3d": 15.0,
    "is_ready_pr": 20.0,
    "is_draft": -25.0,
    "has_passing_ci": 8.0,
    "has_failing_ci": 6.0,
    "awaiting_maintainer_turn": 18.0,
    "human_author": 10.0,
    "maintainer_author": 8.0,
    "has_urgent_label": 10.0,
    "has_bug_label": 5.0,
    "has_waiting_label": -15.0,
    "activity_depth": 6.0,
    "tau_days": 5.0,
}


def extract_item_features(item: Dict[str, Any], tau_days: float = 5.0) -> Dict[str, float]:
    """Extract purely pre-T0 numeric triage features from a `shared_input_digest` entry."""
    is_pr = 1.0 if item["type"] == "pull_request" else 0.0
    is_draft = 1.0 if (is_pr and item.get("is_draft_at_t0", False)) else 0.0
    is_ready_pr = 1.0 if (is_pr and not is_draft) else 0.0

    days_upd = max(0.0, float(item.get("days_since_update_at_t0") or 0))
    recency_inv = 1.0 / (1.0 + days_upd / max(0.5, tau_days))
    fresh_3d = 1.0 if days_upd <= 3.0 else 0.0

    chk = item.get("pr_checks_summary_at_t0") or {}
    total_chk = int(chk.get("total") or 0)
    failing_chk = int(chk.get("failing_count") or 0)
    pending_chk = int(chk.get("pending") or 0)
    has_failing_ci = 1.0 if (is_pr and failing_chk > 0) else 0.0
    has_passing_ci = 1.0 if (is_pr and total_chk > 0 and failing_chk == 0 and pending_chk == 0) else 0.0

    author = str(item.get("author") or "")
    human_author = 0.0 if (is_bot_actor({"login": author}) or "bot" in author.lower()) else 1.0
    maintainer_author = 1.0 if item.get("author_association") in MAINT_ASSOC else 0.0

    thread = item.get("recent_thread_at_t0") or []
    awaiting_turn = 0.0
    if thread:
        last_ev = thread[-1]
        last_assoc = last_ev.get("assoc")
        last_author = str(last_ev.get("author") or "")
        if last_assoc not in MAINT_ASSOC and not is_bot_actor({"login": last_author}):
            awaiting_turn = 1.0
    elif item.get("days_since_last_maintainer_reply_at_t0") is None and human_author > 0:
        awaiting_turn = 0.5

    labels = [l.lower() for l in (item.get("labels_at_t0") or [])]
    has_urgent = 1.0 if any(k in l for l in labels for k in ("security", "urgent", "critical", "regression", "high priority")) else 0.0
    has_bug = 1.0 if any("bug" in l for l in labels) else 0.0
    has_waiting = 1.0 if any(k in l for l in labels for k in ("waiting", "needs info", "needs-info", "stale", "blocked", "on hold")) else 0.0

    activity_depth = min(1.0, math.log1p(int(item.get("total_comment_count_at_t0") or 0)) / 3.0)

    return {
        "recency_inv": recency_inv,
        "fresh_3d": fresh_3d,
        "is_ready_pr": is_ready_pr,
        "is_draft": is_draft,
        "has_passing_ci": has_passing_ci,
        "has_failing_ci": has_failing_ci,
        "awaiting_maintainer_turn": awaiting_turn,
        "human_author": human_author,
        "maintainer_author": maintainer_author,
        "has_urgent_label": has_urgent,
        "has_bug_label": has_bug,
        "has_waiting_label": has_waiting,
        "activity_depth": activity_depth,
    }


def score_s4_deterministic(
    digest: List[Dict[str, Any]],
    weights: Optional[Dict[str, float]] = None,
    k: int = 10,
) -> List[Dict[str, Any]]:
    """Rank clean open items deterministically via weighted T0 triage signals."""
    w = dict(DEFAULT_S4_DET_WEIGHTS)
    if weights:
        w.update(weights)
    tau = float(w.get("tau_days", 5.0))

    scored: List[Tuple[float, int, Dict[str, Any], Dict[str, float]]] = []
    for item in digest:
        feats = extract_item_features(item, tau_days=tau)
        score = sum(float(w.get(fk, 0.0)) * fv for fk, fv in feats.items())
        scored.append((score, int(item["number"]), item, feats))

    scored.sort(key=lambda t: (t[0], -int(t[2].get("days_since_update_at_t0") or 0), t[1]), reverse=True)

    findings: List[Dict[str, Any]] = []
    for rank, (score, num, item, feats) in enumerate(scored[:k], start=1):
        chk = item.get("pr_checks_summary_at_t0") or {}
        reasons = []
        if feats["is_ready_pr"]:
            reasons.append("ready PR")
        elif feats["is_draft"]:
            reasons.append("draft PR")
        if feats["has_failing_ci"]:
            reasons.append("failing CI")
        elif feats["has_passing_ci"]:
            reasons.append("passing CI")
        if feats["awaiting_maintainer_turn"] >= 1.0:
            reasons.append("recent external activity awaiting maintainer turn")
        reasons.append(f"updated {item.get('days_since_update_at_t0')}d ago")

        findings.append({
            "rank": rank,
            "target_item": num,
            "item_type": item["type"],
            "priority": "P1" if rank <= 3 else "P2",
            "category": "pr_triage" if item["type"] == "pull_request" else "issue_triage",
            "title": item["title_at_t0"],
            "why_now": f"Deterministic score {score:.2f}: " + ", ".join(reasons) + ".",
            "recommended_action": "Review/merge PR or reply to latest thread update.",
            "evidence_url": item["url"],
            "cited_facts": {
                "is_draft": bool(item.get("is_draft_at_t0", False)),
                "failing_ci": bool(int(chk.get("failing_count") or 0) > 0),
                "comment_count": int(item.get("total_comment_count_at_t0") or 0),
            },
            "deterministic_score": round(score, 4),
        })
    return findings


def run_s4_deterministic(
    digest: List[Dict[str, Any]],
    repo: str,
    t0_iso: str,
    weights: Optional[Dict[str, float]] = None,
    k: int = 10,
) -> Dict[str, Any]:
    """Run S4_deterministic and pass outputs through the mechanical verifier."""
    from maintainer_brief.verifier import verify_brief_findings

    cands = score_s4_deterministic(digest, weights=weights, k=k)
    verified, rejected = verify_brief_findings(cands, digest, repo, max_items=k)
    return {
        "system": "S4_deterministic",
        "repo": repo,
        "t0": t0_iso,
        "verifier_rejected_count": len(rejected),
        "top_findings": verified,
    }


def tune_s4_det_on_dev(dev_snapshots: List[Dict[str, Any]]) -> Tuple[Dict[str, float], Dict[str, float]]:
    """Coordinate-ascent tuning of S4_deterministic weights strictly on `T_dev`."""
    from replay.metrics import evaluate_system_across_corpus, extract_eval_targets

    targets = {}
    digests = {}
    for snap in dev_snapshots:
        t = extract_eval_targets(snap, window_days=30)
        key = (t["repo"], t["t0"])
        targets[key] = t
        digests[key] = snap["shared_input_digest"]

    def _eval_w(w: Dict[str, float]) -> Tuple[Tuple[float, float], Dict[str, float]]:
        slates = {k: [f["target_item"] for f in score_s4_deterministic(d, weights=w, k=10)] for k, d in digests.items()}
        pooled = evaluate_system_across_corpus(targets, slates)["pooled"]
        return (pooled["r_norm_tier_a_10"], pooled["ndcg_10"]), pooled

    best_w = copy.deepcopy(DEFAULT_S4_DET_WEIGHTS)
    best_obj, best_pooled = _eval_w(best_w)

    search_space = {
        "tau_days": [1.0, 2.0, 5.0, 10.0, 20.0],
        "recency_inv": [15.0, 30.0, 45.0, 60.0],
        "fresh_3d": [0.0, 10.0, 25.0, 40.0],
        "is_ready_pr": [0.0, 10.0, 20.0, 35.0, 50.0],
        "is_draft": [-30.0, -15.0, -5.0, 0.0],
        "has_passing_ci": [0.0, 8.0, 18.0],
        "has_failing_ci": [-10.0, 0.0, 8.0, 18.0],
        "awaiting_maintainer_turn": [0.0, 10.0, 20.0, 30.0],
        "human_author": [0.0, 10.0, 20.0],
        "maintainer_author": [-5.0, 0.0, 10.0, 25.0],
        "has_urgent_label": [0.0, 10.0, 20.0],
        "has_bug_label": [-5.0, 0.0, 8.0],
        "has_waiting_label": [-25.0, -10.0, 0.0],
        "activity_depth": [-5.0, 0.0, 8.0, 15.0],
    }

    for _ in range(2):
        for param, vals in search_space.items():
            for v in vals:
                trial = dict(best_w)
                trial[param] = v
                obj, pooled = _eval_w(trial)
                if obj > best_obj:
                    best_obj = obj
                    best_w = trial
                    best_pooled = pooled

    return best_w, best_pooled
