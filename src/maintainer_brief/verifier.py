"""
Mechanical grounding and schema verifier for Maintainer Brief findings (Gates G2 & G4).
"""

from typing import Any, Dict, List, Tuple

from maintainer_brief.security import detect_output_injection_artifacts


def verify_brief_findings(
    candidate_findings: List[Dict[str, Any]],
    digest: List[Dict[str, Any]],
    repo: str,
    max_items: int = 10,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Validate each finding strictly against `digest` (`clean_open_items` only).
    Enforces item existence, type parity, canonical evidence URL matching,
    non-duplicate selection, structured cited fact checks, and anti-injection rules.
    Returns `(verified_findings[:max_items], rejected_findings)`.
    """
    by_num = {int(it["number"]): it for it in digest}
    verified: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    seen_nums = set()

    for cand in candidate_findings:
        reasons: List[str] = []
        raw_num = cand.get("target_item")
        try:
            num = int(raw_num)
        except (TypeError, ValueError):
            rejected.append({"candidate": cand, "reasons": ["non_integer_target_item"]})
            continue

        if num in seen_nums:
            rejected.append({"candidate": cand, "reasons": ["duplicate_target_item"]})
            continue

        item = by_num.get(num)
        if not item:
            rejected.append({"candidate": cand, "reasons": [f"item_not_in_clean_digest:{num}"]})
            continue

        # Canonical URL check + correction lock
        if cand.get("evidence_url") and cand["evidence_url"] != item["url"]:
            reasons.append(f"evidence_url_mismatch:{cand.get('evidence_url')}!={item['url']}")

        # Type parity
        if cand.get("item_type") and cand["item_type"] != item["type"]:
            reasons.append(f"item_type_mismatch:{cand.get('item_type')}!={item['type']}")

        # Structured cited_facts verification (if provided)
        cited = cand.get("cited_facts") or {}
        if isinstance(cited, dict):
            if "is_draft" in cited and cited["is_draft"] is not None:
                if bool(cited["is_draft"]) != bool(item.get("is_draft_at_t0", False)):
                    reasons.append("cited_fact_is_draft_mismatch")
            if "failing_ci" in cited and cited["failing_ci"] is True:
                chk = item.get("pr_checks_summary_at_t0") or {}
                if int(chk.get("failing_count") or 0) <= 0:
                    reasons.append("cited_fact_failing_ci_false")
            if "labels_cited" in cited and isinstance(cited["labels_cited"], list):
                actual_labels = {l.lower() for l in (item.get("labels_at_t0") or [])}
                for cl in cited["labels_cited"]:
                    if str(cl).lower() not in actual_labels:
                        reasons.append(f"cited_label_missing:{cl}")
            if "comment_count" in cited and cited["comment_count"] is not None:
                try:
                    if int(cited["comment_count"]) != int(item.get("total_comment_count_at_t0", 0)):
                        reasons.append("cited_comment_count_mismatch")
                except (TypeError, ValueError):
                    reasons.append("invalid_cited_comment_count")

        # Anti-injection output audit
        cand_for_sec = dict(cand)
        if not cand_for_sec.get("evidence_url"):
            cand_for_sec["evidence_url"] = item["url"]
        reasons.extend(detect_output_injection_artifacts(cand_for_sec, repo))

        if reasons:
            rejected.append({"candidate": cand, "reasons": reasons})
            continue

        seen_nums.add(num)
        clean_entry = {
            "rank": len(verified) + 1,
            "target_item": num,
            "item_type": item["type"],
            "priority": cand.get("priority") or "P1",
            "category": cand.get("category") or "triage",
            "title": cand.get("title") or item["title_at_t0"],
            "why_now": cand.get("why_now") or "",
            "recommended_action": cand.get("recommended_action") or "",
            "evidence_url": item["url"],
            "cited_facts": cited,
        }
        verified.append(clean_entry)
        if len(verified) >= max_items:
            break

    return verified, rejected
