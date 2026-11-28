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
        if not isinstance(cand, dict):
            rejected.append({"candidate": cand, "reasons": ["non_dict_candidate"]})
            continue

        reasons: List[str] = []
        raw_num = cand.get("target_item")
        if isinstance(raw_num, bool) or not isinstance(raw_num, int):
            rejected.append({"candidate": cand, "reasons": ["non_integer_target_item"]})
            continue
        num = raw_num

        if num in seen_nums:
            rejected.append({"candidate": cand, "reasons": ["duplicate_target_item"]})
            continue

        item = by_num.get(num)
        if not item:
            rejected.append({"candidate": cand, "reasons": [f"item_not_in_clean_digest:{num}"]})
            continue

        # Canonical URL check (required, non-empty, exact match)
        ev_url = cand.get("evidence_url")
        if not isinstance(ev_url, str) or not ev_url.strip():
            reasons.append("missing_evidence_url")
        elif ev_url != item["url"]:
            reasons.append(f"evidence_url_mismatch:{ev_url}!={item['url']}")

        # Type parity (required, non-empty, exact match)
        cand_type = cand.get("item_type")
        if not isinstance(cand_type, str) or not cand_type.strip():
            reasons.append("missing_item_type")
        elif cand_type != item["type"]:
            reasons.append(f"item_type_mismatch:{cand_type}!={item['type']}")

        # Structured cited_facts verification (if provided)
        raw_cited = cand.get("cited_facts")
        if "cited_facts" in cand and raw_cited is not None and not isinstance(raw_cited, dict):
            reasons.append("invalid_cited_facts")
            cited: Dict[str, Any] = {}
        else:
            cited = raw_cited or {}

        if isinstance(raw_cited, dict):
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
                cc_raw = cited["comment_count"]
                if isinstance(cc_raw, bool) or not isinstance(cc_raw, int):
                    reasons.append("invalid_cited_comment_count")
                elif cc_raw != int(item.get("total_comment_count_at_t0", 0)):
                    reasons.append("cited_comment_count_mismatch")

        # Anti-injection output audit
        reasons.extend(detect_output_injection_artifacts(cand, repo))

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
