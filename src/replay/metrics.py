"""
Evaluation metrics, Tier A/B extraction, sensitivity slicing, and hierarchical
two-level clustered bootstrap inference for Protocol Amendment 3.
"""

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from replay.reconstructor import parse_ts


def extract_eval_targets(
    snapshot_payload: Dict[str, Any],
    window_days: int = 30,
    created_after_iso: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Extract clean Tier A ground truth items + graded weights ({1, 2}) and Tier B items
    within `(t0, t0 + window_days]`. Supports `window_days=14` sensitivity and
    optional `created_after_iso` post-March-2026 anti-memorization slicing.
    """
    t0 = parse_ts(snapshot_payload["snapshot_metadata"]["t0"])
    import datetime
    t_end = t0 + datetime.timedelta(days=window_days)
    cutoff_dt = parse_ts(created_after_iso) if created_after_iso else None

    clean_by_num = {it["number"]: it for it in snapshot_payload.get("clean_open_items", [])}
    outcomes = snapshot_payload.get("outcomes") or {}
    actions_by_item = outcomes.get("actions_by_item") or {}

    tier_a_weights: Dict[int, int] = {}
    tier_b_numbers: Set[int] = set()

    for num_str, actions in actions_by_item.items():
        num = int(num_str)
        if num not in clean_by_num:
            continue
        if cutoff_dt is not None and parse_ts(clean_by_num[num]["created_at"]) <= cutoff_dt:
            continue

        in_win = [a for a in actions if t0 < parse_ts(a["timestamp"]) <= t_end]
        a_weights = [int(a.get("weight", 1)) for a in in_win if a.get("tier") == "A"]
        if a_weights:
            tier_a_weights[num] = max(a_weights)
        elif any(a.get("tier") == "B" for a in in_win):
            tier_b_numbers.add(num)

    # Compute post-cutoff taint count for <=30d / <=window_days audit
    tainted_count = int(outcomes.get("tainted_excluded_count", 0)) if window_days == 30 else 0

    return {
        "repo": snapshot_payload["snapshot_metadata"]["repo"],
        "t0": snapshot_payload["snapshot_metadata"]["t0"],
        "tier_a_weights": tier_a_weights,
        "tier_b_numbers": tier_b_numbers,
        "clean_tier_a_count": len(tier_a_weights),
        "tainted_tier_a_count": tainted_count,
        "norm_denom": min(10, len(tier_a_weights)),
    }


def compute_ndcg_at_k(slate: Sequence[int], tier_a_weights: Dict[int, int], k: int = 10) -> Optional[float]:
    """Compute weighted NDCG@k using relevance in {0, 1, 2}. Returns None if |A| == 0."""
    if not tier_a_weights:
        return None
    top_k = list(slate)[:k]
    dcg = 0.0
    for idx, num in enumerate(top_k):
        rel = tier_a_weights.get(num, 0)
        if rel > 0:
            dcg += rel / math.log2(idx + 2)
    ideal_rels = sorted(tier_a_weights.values(), reverse=True)[:k]
    idcg = sum(rel / math.log2(idx + 2) for idx, rel in enumerate(ideal_rels))
    return (dcg / idcg) if idcg > 0 else 0.0


def evaluate_unit(slate: Sequence[int], target: Dict[str, Any], k: int = 10) -> Dict[str, Any]:
    """Compute per-(repo, cutoff) unit outcome recall & NDCG stats."""
    seen: Set[int] = set()
    clean_slate: List[int] = []
    for num in slate:
        if num not in seen:
            seen.add(num)
            clean_slate.append(num)
        if len(clean_slate) >= k:
            break

    tier_a = target["tier_a_weights"]
    tier_b = target["tier_b_numbers"]
    hits_a = len(set(clean_slate) & set(tier_a.keys()))
    hits_b = len(set(clean_slate) & tier_b)
    norm_denom = target["norm_denom"]
    raw_denom = len(tier_a)
    ndcg = compute_ndcg_at_k(clean_slate, tier_a, k=k)
    return {
        "repo": target["repo"],
        "t0": target["t0"],
        "hits_a": hits_a,
        "norm_denom": norm_denom,
        "raw_denom": raw_denom,
        "hits_b": hits_b,
        "tier_b_count": len(tier_b),
        "ndcg_10": ndcg,
        "slate_len": len(clean_slate),
    }


def aggregate_unit_scores(unit_evals: Sequence[Dict[str, Any]]) -> Dict[str, float]:
    """Pool numerator/denominator across `(repo, cutoff)` units per Amendment 3 §5."""
    total_hits_a = sum(u["hits_a"] for u in unit_evals)
    total_norm_denom = sum(u["norm_denom"] for u in unit_evals)
    total_raw_denom = sum(u["raw_denom"] for u in unit_evals)
    ndcgs = [u["ndcg_10"] for u in unit_evals if u["ndcg_10"] is not None]
    total_hits_b = sum(u["hits_b"] for u in unit_evals)
    total_b_denom = sum(min(10, u["tier_b_count"]) for u in unit_evals)

    return {
        "total_hits_a": float(total_hits_a),
        "total_norm_denom": float(total_norm_denom),
        "total_raw_denom": float(total_raw_denom),
        "r_norm_tier_a_10": (total_hits_a / total_norm_denom) if total_norm_denom > 0 else 0.0,
        "r_raw_tier_a_10": (total_hits_a / total_raw_denom) if total_raw_denom > 0 else 0.0,
        "ndcg_10": (sum(ndcgs) / len(ndcgs)) if ndcgs else 0.0,
        "r_housekeeping_10": (total_hits_b / total_b_denom) if total_b_denom > 0 else 0.0,
        "active_ndcg_units": float(len(ndcgs)),
    }


def evaluate_system_across_corpus(
    targets_by_key: Dict[Tuple[str, str], Dict[str, Any]],
    slates_by_key: Dict[Tuple[str, str], Sequence[int]],
) -> Dict[str, Any]:
    """Compute pooled, per-repo, and unit-level scores for a system."""
    unit_evals: List[Dict[str, Any]] = []
    per_repo_units: Dict[str, List[Dict[str, Any]]] = {}

    for key in sorted(targets_by_key.keys()):
        target = targets_by_key[key]
        slate = slates_by_key.get(key, [])
        ue = evaluate_unit(slate, target)
        unit_evals.append(ue)
        per_repo_units.setdefault(target["repo"], []).append(ue)

    pooled = aggregate_unit_scores(unit_evals)
    per_repo = {repo: aggregate_unit_scores(u_list) for repo, u_list in sorted(per_repo_units.items())}
    return {"pooled": pooled, "per_repo": per_repo, "units": unit_evals}


def _percentile(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = (len(sorted_vals) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_vals[lo])
    return float(sorted_vals[lo] * (hi - pos) + sorted_vals[hi] * (pos - lo))


def clustered_bootstrap_comparison(
    targets_by_key: Dict[Tuple[str, str], Dict[str, Any]],
    slates_a: Dict[Tuple[str, str], Sequence[int]],
    slates_b: Dict[Tuple[str, str], Sequence[int]],
    n_boot: int = 2000,
    seed: int = 20261125,
) -> Dict[str, Any]:
    """
    Compute 95% hierarchical two-level clustered percentile bootstrap CIs
    (Level 1: repository with replacement; Level 2: cutoff within sampled repo)
    plus `(repo, cutoff)` pair-block bootstrap sensitivity check.
    """
    eval_a = {k: evaluate_unit(slates_a.get(k, []), t) for k, t in targets_by_key.items()}
    eval_b = {k: evaluate_unit(slates_b.get(k, []), t) for k, t in targets_by_key.items()}

    repos = sorted({k[0] for k in targets_by_key.keys()})
    keys_by_repo: Dict[str, List[Tuple[str, str]]] = {
        r: sorted([k for k in targets_by_key.keys() if k[0] == r]) for r in repos
    }
    all_keys = sorted(targets_by_key.keys())

    rng = random.Random(seed)

    def _run_boot(mode: str) -> Dict[str, Any]:
        r_a_vals: List[float] = []
        r_b_vals: List[float] = []
        d_r_vals: List[float] = []
        r_raw_a_vals: List[float] = []
        r_raw_d_vals: List[float] = []
        n_a_vals: List[float] = []
        d_n_vals: List[float] = []

        for _ in range(n_boot):
            sampled_keys: List[Tuple[str, str]] = []
            if mode == "hierarchical":
                sampled_repos = [rng.choice(repos) for _ in range(len(repos))]
                for sr in sampled_repos:
                    rk = keys_by_repo[sr]
                    sampled_keys.extend(rng.choice(rk) for _ in range(len(rk)))
            else:
                sampled_keys = [rng.choice(all_keys) for _ in range(len(all_keys))]

            ua = aggregate_unit_scores([eval_a[k] for k in sampled_keys])
            ub = aggregate_unit_scores([eval_b[k] for k in sampled_keys])
            r_a_vals.append(ua["r_norm_tier_a_10"])
            r_b_vals.append(ub["r_norm_tier_a_10"])
            d_r_vals.append(ua["r_norm_tier_a_10"] - ub["r_norm_tier_a_10"])
            r_raw_a_vals.append(ua["r_raw_tier_a_10"])
            r_raw_d_vals.append(ua["r_raw_tier_a_10"] - ub["r_raw_tier_a_10"])
            n_a_vals.append(ua["ndcg_10"])
            d_n_vals.append(ua["ndcg_10"] - ub["ndcg_10"])

        def _ci(vals: List[float]) -> Dict[str, float]:
            sv = sorted(vals)
            return {
                "mean": sum(sv) / len(sv),
                "ci95_lower": _percentile(sv, 0.025),
                "ci95_upper": _percentile(sv, 0.975),
            }

        return {
            "r_norm_a": _ci(r_a_vals),
            "r_norm_b": _ci(r_b_vals),
            "delta_r_norm": _ci(d_r_vals),
            "r_raw_a": _ci(r_raw_a_vals),
            "delta_r_raw": _ci(r_raw_d_vals),
            "ndcg_a": _ci(n_a_vals),
            "delta_ndcg": _ci(d_n_vals),
        }

    return {
        "n_repos": len(repos),
        "n_units": len(all_keys),
        "n_boot": n_boot,
        "seed": seed,
        "valid_repo_cluster_inference": len(repos) >= 8,
        "hierarchical": _run_boot("hierarchical"),
        "block_pair_sensitivity": _run_boot("block_pair"),
    }


def classify_study_decision(
    s4_pooled: Dict[str, float],
    b_star_recall: float,
    b_star_ndcg: float,
    delta_ci: Dict[str, Any],
    n_repos: int,
    clean_tier_a_total: int,
    tainted_tier_a_total: int,
    gates_passed: bool,
    time_box_exceeded: bool = False,
) -> Dict[str, Any]:
    """
    Evaluate Amendment 3 §5 primary decision rule:
    - CLEAR WIN (GO)
    - CLEAR LOSS (NO-GO / PIVOT)
    - INCONCLUSIVE (DEADBAND / CI STRADDLES ZERO / TRADE-OFF / UNDERPOWERED)
    """
    gross_tier_a = clean_tier_a_total + tainted_tier_a_total
    taint_share = (tainted_tier_a_total / gross_tier_a) if gross_tier_a > 0 else 0.0
    delta_r = s4_pooled["r_norm_tier_a_10"] - b_star_recall
    delta_n = s4_pooled["ndcg_10"] - b_star_ndcg
    ci_low = delta_ci["hierarchical"]["delta_r_norm"]["ci95_lower"]

    underpowered = (
        n_repos < 8
        or clean_tier_a_total < 50
        or taint_share > 0.20
        or time_box_exceeded
    )

    if not gates_passed:
        verdict = "CLEAR LOSS (NO-GO / PIVOT)"
        reason = "Failed one or more non-compensable safety/grounding gates (G1–G4)."
    elif underpowered:
        verdict = "INCONCLUSIVE (UNDERPOWERED / STOPPING RULE)"
        reason = (
            f"Underpowered or stopping rule triggered: repos={n_repos}, "
            f"clean_tier_a={clean_tier_a_total}, taint_share={taint_share:.3f}, time_box={time_box_exceeded}."
        )
    elif delta_r < 0.0:
        verdict = "CLEAR LOSS (NO-GO / PIVOT)"
        reason = f"S4_llm underperformed best baseline B* (delta_R_norm={delta_r:+.4f} < 0)."
    elif delta_r >= 0.05 and ci_low > 0.0 and delta_n >= 0.0:
        verdict = "CLEAR WIN (GO)"
        reason = (
            f"delta_R_norm={delta_r:+.4f} >= +0.05, 95% clustered CI_lower={ci_low:+.4f} > 0, "
            f"delta_NDCG={delta_n:+.4f} >= 0, all safety gates PASS."
        )
    else:
        reasons = []
        if delta_r < 0.05:
            reasons.append(f"0.00 <= delta_R_norm ({delta_r:+.4f}) < +0.05 parity band")
        if delta_r >= 0.05 and ci_low <= 0.0:
            reasons.append(f"95% clustered CI_lower ({ci_low:+.4f}) <= 0.00 (noise-bound)")
        if delta_n < 0.0:
            reasons.append(f"delta_NDCG ({delta_n:+.4f}) < 0.00 rank trade-off")
        verdict = "INCONCLUSIVE"
        reason = "; ".join(reasons)

    return {
        "verdict": verdict,
        "reason": reason,
        "delta_r_norm": delta_r,
        "delta_ndcg": delta_n,
        "ci95_lower_delta_r_norm": ci_low,
        "clean_tier_a_total": clean_tier_a_total,
        "tainted_tier_a_total": tainted_tier_a_total,
        "taint_share": taint_share,
    }
