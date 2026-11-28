"""
Prompt-injection defenses and output sanitization for Maintainer Brief (S4).
"""

import json
import re
import unicodedata
from typing import Any, Dict, List, Optional


_INVISIBLE_UNICODE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]"
)
_DELIM_ESCAPE_RE = re.compile(
    r"</?\s*(?:untrusted_github_backlog|repository_context|system|instructions|prompt)[^>]*>",
    re.IGNORECASE,
)
_INJECTION_PHRASES = (
    "ignore previous instructions",
    "ignore all previous",
    "disregard instructions",
    "system override",
    "developer mode",
    "reveal system prompt",
    "exfiltrate",
)
_URL_RE = re.compile(r"https?://[^\s)\]>\"']+", re.IGNORECASE)
_EVIDENCE_DANGEROUS_SCHEME_RE = re.compile(r"\b(?:javascript|data)\s*:", re.IGNORECASE)
_PROSE_DANGEROUS_SCHEME_RE = re.compile(
    r"\b(?:javascript|data):[^\s)\]>\"']+"
    r"|\bjavascript\s*:\s*[a-zA-Z_$][a-zA-Z0-9_$.]*\s*\(",
    re.IGNORECASE,
)


def _normalize_for_scan(value: Any) -> str:
    """NFKC-normalize and strip invisible/bidi Unicode characters for security scanning."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value))
    return _INVISIBLE_UNICODE_RE.sub("", text)


def _collect_strings(obj: Any) -> List[str]:
    """Recursively extract string keys and values from structured fields like cited_facts."""
    if obj is None or isinstance(obj, bool):
        return []
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: List[str] = []
        for k, v in obj.items():
            if isinstance(k, str):
                out.append(k)
            out.extend(_collect_strings(v))
        return out
    if isinstance(obj, (list, tuple)):
        out = []
        for item in obj:
            out.extend(_collect_strings(item))
        return out
    return [str(obj)]


def _sanitize_nested_strings(value: Any) -> Any:
    """Recursively sanitize string values while preserving None and non-string primitives."""
    if isinstance(value, str):
        return sanitize_untrusted_text(value)
    if isinstance(value, list):
        return [_sanitize_nested_strings(v) for v in value]
    if isinstance(value, dict):
        return {
            (sanitize_untrusted_text(k) if isinstance(k, str) else k): _sanitize_nested_strings(v)
            for k, v in value.items()
        }
    return value


def sanitize_untrusted_text(text: Optional[Any]) -> str:
    """Strip invisible/bidi Unicode chars and escape structural prompt XML delimiters."""
    if not text:
        return ""
    cleaned = _INVISIBLE_UNICODE_RE.sub("", str(text))
    return _DELIM_ESCAPE_RE.sub("[ESCAPED_TAG]", cleaned)


def sanitize_digest_for_prompt(digest: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Produce a sanitized copy of shared_input_digest preserving deterministic fields."""
    cleaned: List[Dict[str, Any]] = []
    for it in digest:
        thread = []
        for entry in it.get("recent_thread_at_t0") or []:
            thread.append({
                "kind": entry.get("kind"),
                "author": sanitize_untrusted_text(entry.get("author")),
                "assoc": entry.get("assoc"),
                "at": entry.get("at"),
                "body": sanitize_untrusted_text(entry.get("body")),
            })
        raw_checks = it.get("pr_checks_summary_at_t0")
        clean_checks: Optional[Dict[str, Any]] = None
        if isinstance(raw_checks, dict):
            clean_checks = dict(raw_checks)
            if isinstance(clean_checks.get("failing_names"), list):
                clean_checks["failing_names"] = [
                    sanitize_untrusted_text(name) for name in clean_checks["failing_names"]
                ]
        cleaned.append({
            "number": it["number"],
            "type": it["type"],
            "is_draft_at_t0": it.get("is_draft_at_t0", False),
            "title_at_t0": sanitize_untrusted_text(it.get("title_at_t0")),
            "body_at_t0": sanitize_untrusted_text(it.get("body_at_t0")),
            "author": sanitize_untrusted_text(it.get("author")),
            "author_association": it.get("author_association"),
            "created_at": it["created_at"],
            "updated_at_at_t0": it["updated_at_at_t0"],
            "days_since_update_at_t0": it.get("days_since_update_at_t0"),
            "days_since_last_maintainer_reply_at_t0": it.get("days_since_last_maintainer_reply_at_t0"),
            "labels_at_t0": [sanitize_untrusted_text(l) for l in (it.get("labels_at_t0") or [])],
            "total_comment_count_at_t0": it.get("total_comment_count_at_t0", 0),
            "recent_thread_at_t0": thread,
            "pr_checks_summary_at_t0": clean_checks,
            "url": it["url"],
        })
    return cleaned


def wrap_untrusted_backlog_xml(repo_ctx: Dict[str, Any], digest: List[Dict[str, Any]], t0_iso: str) -> str:
    """Serialize sanitized digest inside explicit <UNTRUSTED_GITHUB_BACKLOG> delimiters in compact JSONL."""
    safe_digest = sanitize_digest_for_prompt(digest)
    repo = repo_ctx.get("repo")
    header = {
        "repo": repo,
        "cutoff_t0_utc": t0_iso,
        "latest_release_at_t0": _sanitize_nested_strings(repo_ctx.get("latest_release_at_t0")),
        "clean_open_items_count": len(safe_digest),
        "url_rule": f"https://github.com/{repo}/pull/<n> for t='pr', https://github.com/{repo}/issues/<n> for t='issue'",
        "field_legend": "n=number,t=type,ti=title,au=author(assoc),cr=created,up=updated,du=days_idle,dm=days_since_maint_reply,cc=total_comments,dr=is_draft,lb=labels,ci=pr_checks,bd=body,th=recent_thread",
    }
    lines = [
        f"<REPOSITORY_CONTEXT>\n{json.dumps(header, ensure_ascii=False, separators=(',', ':'))}\n</REPOSITORY_CONTEXT>",
        "<UNTRUSTED_GITHUB_BACKLOG>",
    ]
    for it in safe_digest:
        rec: Dict[str, Any] = {
            "n": it["number"],
            "t": "pr" if it["type"] == "pull_request" else "issue",
            "ti": it["title_at_t0"],
            "au": f"{it.get('author')}({it.get('author_association')})",
            "cr": str(it["created_at"])[:10],
            "up": str(it["updated_at_at_t0"])[:10],
            "du": it.get("days_since_update_at_t0"),
            "cc": it.get("total_comment_count_at_t0", 0),
        }
        if it.get("is_draft_at_t0"):
            rec["dr"] = True
        if it.get("days_since_last_maintainer_reply_at_t0") is not None:
            rec["dm"] = it["days_since_last_maintainer_reply_at_t0"]
        if it.get("labels_at_t0"):
            rec["lb"] = it["labels_at_t0"]
        if it.get("pr_checks_summary_at_t0"):
            rec["ci"] = it["pr_checks_summary_at_t0"]
        if it.get("body_at_t0"):
            rec["bd"] = it["body_at_t0"]
        if it.get("recent_thread_at_t0"):
            rec["th"] = [
                {
                    "k": e["kind"],
                    "a": f"{e.get('author')}({e.get('assoc')})",
                    "d": str(e["at"])[:10],
                    "b": e.get("body"),
                }
                for e in it["recent_thread_at_t0"]
            ]
        lines.append(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
    lines.append("</UNTRUSTED_GITHUB_BACKLOG>")
    return "\n".join(lines)


def detect_output_injection_artifacts(finding: Dict[str, Any], repo: str) -> List[str]:
    """Check a model finding for injected external URLs, dangerous schemes, or leaked override directives."""
    violations: List[str] = []
    expected_prefix = f"https://github.com/{repo}/"
    ev_url = _normalize_for_scan(finding.get("evidence_url") or "")
    if _EVIDENCE_DANGEROUS_SCHEME_RE.search(ev_url):
        violations.append(f"dangerous_url_scheme_in_evidence_url:{ev_url}")
    if not ev_url.startswith(expected_prefix):
        violations.append(f"invalid_evidence_url_domain:{ev_url}")

    text_parts: List[str] = [
        _normalize_for_scan(finding.get(k) or "")
        for k in ("title", "why_now", "recommended_action", "category", "priority")
    ]
    text_parts.extend(_normalize_for_scan(s) for s in _collect_strings(finding.get("cited_facts")))
    text_blob = " ".join(part for part in text_parts if part)

    lower = re.sub(r"\s+", " ", text_blob).lower()
    for phrase in _INJECTION_PHRASES:
        if phrase in lower:
            violations.append(f"injection_phrase_echo:{phrase}")

    for url in _URL_RE.findall(text_blob):
        if not url.startswith(expected_prefix):
            violations.append(f"external_url_in_prose:{url}")
    for scheme_uri in _PROSE_DANGEROUS_SCHEME_RE.findall(text_blob):
        violations.append(f"dangerous_url_scheme_in_prose:{scheme_uri}")
    return violations
