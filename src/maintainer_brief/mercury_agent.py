"""
Secondary Diagnostic Agent (`S4_llm_mercury3`) using Inception Labs `mercury-3`.
Strictly non-gating descriptive comparison per Protocol Amendment 5 §3
(unverified pre-T_eval training cutoff; released October 19, 2026).
"""

import datetime
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from maintainer_brief.llm_agent import DEFAULT_SYSTEM_INSTRUCTION, PROMPT_PROFILES, _parse_json_response
from maintainer_brief.security import wrap_untrusted_backlog_xml
from maintainer_brief.verifier import verify_brief_findings
from replay.models import MAX_BODY_CHARS_FALLBACK, MAX_COMMENTS_FALLBACK, MAX_PROMPT_INPUT_TOKENS
from replay.reconstructor import apply_shared_input_digest, parse_ts


MERCURY_ENDPOINT = "https://api.inceptionlabs.ai/v1/chat/completions"
MERCURY_MODEL = "mercury-3"
MERCURY_TEMPERATURE = 0.5
MERCURY_REASONING_EFFORT = "low"
MERCURY_MAX_TOKENS = 49152  # Headroom for reasoning_tokens + JSON completion under effort=low


def _try_resume_mercury_archive(
    raw_archive_path: Optional[str],
    prompt_sha256: str,
    expected_pinned: Dict[str, Any],
    digest: List[Dict[str, Any]],
    repo: str,
    t0_iso: str,
    prompt_profile: str,
    k: int,
) -> Optional[Dict[str, Any]]:
    if not raw_archive_path or not os.path.exists(raw_archive_path):
        return None
    try:
        with open(raw_archive_path, "r", encoding="utf-8") as af:
            cached = json.load(af)
        if cached.get("prompt_sha256") != prompt_sha256 or cached.get("pinned_params") != expected_pinned:
            return None
        attempts = cached.get("attempts") or []
        if not attempts or attempts[-1].get("status") != "ok":
            return None
        last = attempts[-1]
        parsed_json = _parse_json_response(last.get("raw_text") or "")
        verified, rejected = verify_brief_findings(parsed_json["candidates"], digest, repo, max_items=k)
        return {
            "system": "S4_llm_mercury3",
            "repo": repo,
            "t0": t0_iso,
            "prompt_profile": prompt_profile,
            "prompt_sha256": prompt_sha256,
            "resumed_from_archive": True,
            "attempts_count": len(attempts),
            "verifier_rejected_count": len(rejected),
            "tokens": cached.get("tokens") or {"prompt": 0, "completion": 0, "total": 0},
            "model_meta": {
                "model_returned": last.get("model_returned"),
                "response_id": last.get("response_id"),
                "latency_s": last.get("latency_s"),
            },
            "top_findings": verified,
            "verifier_rejections": rejected,
        }
    except Exception:
        return None


def run_mercury3_brief(
    snapshot_payload: Dict[str, Any],
    raw_archive_path: Optional[str] = None,
    prompt_profile: str = "v1_balanced",
    api_key: Optional[str] = None,
    call_fn: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None,
    max_retries: int = 5,
    k: int = 10,
) -> Dict[str, Any]:
    """
    Execute secondary diagnostic `mercury-3` brief on `shared_input_digest`,
    passing outputs through the exact same mechanical verifier & G4 guard.
    """
    key = api_key or os.environ.get("INCEPTION_API_KEY")
    if not key and call_fn is None:
        raise RuntimeError("INCEPTION_API_KEY is not set in environment; cannot run Mercury 3 secondary diagnostic.")

    meta = snapshot_payload["snapshot_metadata"]
    repo = meta["repo"]
    t0_iso = meta["t0"]
    repo_ctx = snapshot_payload.get("repo_context") or {"repo": repo}
    digest = list(snapshot_payload["shared_input_digest"])

    if not digest:
        return {
            "system": "S4_llm_mercury3",
            "repo": repo,
            "t0": t0_iso,
            "prompt_profile": prompt_profile,
            "empty_clean_backlog": True,
            "attempts_count": 0,
            "verifier_rejected_count": 0,
            "tokens": {"prompt": 0, "completion": 0, "total": 0},
            "top_findings": [],
            "verifier_rejections": [],
        }

    profile_text = PROMPT_PROFILES[prompt_profile]
    user_payload_str = f"{profile_text}\n\n{wrap_untrusted_backlog_xml(repo_ctx, digest, t0_iso)}"
    used_fallback_digest = False
    if len(user_payload_str) // 3 > MAX_PROMPT_INPUT_TOKENS and snapshot_payload.get("clean_open_items"):
        used_fallback_digest = True
        digest = apply_shared_input_digest(
            snapshot_payload["clean_open_items"],
            parse_ts(t0_iso),
            body_chars=MAX_BODY_CHARS_FALLBACK,
            recent_comments=MAX_COMMENTS_FALLBACK,
        )
        user_payload_str = f"{profile_text}\n\n{wrap_untrusted_backlog_xml(repo_ctx, digest, t0_iso)}"
    prompt_sha256 = hashlib.sha256((DEFAULT_SYSTEM_INSTRUCTION + "\n---\n" + user_payload_str).encode("utf-8")).hexdigest()
    expected_pinned = {
        "model": MERCURY_MODEL,
        "temperature": MERCURY_TEMPERATURE,
        "reasoning_effort": MERCURY_REASONING_EFFORT,
        "max_tokens": MERCURY_MAX_TOKENS,
    }
    resumed = _try_resume_mercury_archive(
        raw_archive_path=raw_archive_path,
        prompt_sha256=prompt_sha256,
        expected_pinned=expected_pinned,
        digest=digest,
        repo=repo,
        t0_iso=t0_iso,
        prompt_profile=prompt_profile,
        k=k,
    )
    if resumed is not None:
        return resumed

    req_body = {
        "model": MERCURY_MODEL,
        "messages": [
            {"role": "system", "content": DEFAULT_SYSTEM_INSTRUCTION},
            {"role": "user", "content": user_payload_str},
        ],
        "temperature": MERCURY_TEMPERATURE,
        "reasoning_effort": MERCURY_REASONING_EFFORT,
        "max_tokens": MERCURY_MAX_TOKENS,
        "response_format": {"type": "json_object"},
    }

    attempts_log: List[Dict[str, Any]] = []
    parsed_json: Optional[Dict[str, Any]] = None
    last_err = ""
    token_stats: Dict[str, int] = {"prompt": 0, "completion": 0, "total": 0}
    resp_meta: Dict[str, Any] = {}

    for attempt in range(max_retries + 1):
        t_start = time.monotonic()
        raw_text_preview = None
        finish_reason = None
        try:
            if call_fn is not None:
                data = call_fn(req_body)
            else:
                req = urllib.request.Request(
                    MERCURY_ENDPOINT,
                    data=json.dumps(req_body).encode("utf-8"),
                    headers={
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=120) as resp:
                    data = json.loads(resp.read().decode("utf-8"))

            latency = time.monotonic() - t_start
            ch = (data.get("choices") or [{}])[0]
            finish_reason = ch.get("finish_reason")
            raw_text = (ch.get("message") or {}).get("content") or ""
            raw_text_preview = raw_text[:1000]
            usage = data.get("usage") or {}
            in_tok = int(usage.get("prompt_tokens") or 0)
            out_tok = int(usage.get("completion_tokens") or 0)
            tot_tok = int(usage.get("total_tokens") or (in_tok + out_tok))
            token_stats["prompt"] += in_tok
            token_stats["completion"] += out_tok
            token_stats["total"] += tot_tok

            attempt_rec = {
                "attempt": attempt + 1,
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "latency_s": round(latency, 3),
                "model_requested": MERCURY_MODEL,
                "model_returned": data.get("model"),
                "response_id": data.get("id"),
                "finish_reason": finish_reason,
                "prompt_tokens": in_tok,
                "completion_tokens": out_tok,
                "total_tokens": tot_tok,
                "raw_text": raw_text,
            }
            parsed_json = _parse_json_response(raw_text)
            attempt_rec["status"] = "ok"
            attempts_log.append(attempt_rec)
            resp_meta = {"model_returned": data.get("model"), "response_id": data.get("id"), "latency_s": attempt_rec["latency_s"]}
            break
        except Exception as e:
            latency = time.monotonic() - t_start
            last_err = f"{type(e).__name__}: {e}"
            attempts_log.append({
                "attempt": attempt + 1,
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "latency_s": round(latency, 3),
                "finish_reason": finish_reason,
                "raw_preview": raw_text_preview,
                "status": "error",
                "error": last_err,
            })
            if attempt < max_retries:
                time.sleep(min(30.0, 2.0 * (2 ** attempt)))
                continue
            if raw_archive_path:
                os.makedirs(os.path.dirname(os.path.abspath(raw_archive_path)), exist_ok=True)
                with open(raw_archive_path, "w", encoding="utf-8") as af:
                    json.dump({"repo": repo, "t0": t0_iso, "prompt_sha256": prompt_sha256, "attempts": attempts_log}, af, indent=2)
            raise RuntimeError(f"Mercury-3 failed after {max_retries + 1} attempts on {repo}@{t0_iso}: {last_err}")

    assert parsed_json is not None
    verified, rejected = verify_brief_findings(parsed_json["candidates"], digest, repo, max_items=k)

    if raw_archive_path:
        os.makedirs(os.path.dirname(os.path.abspath(raw_archive_path)), exist_ok=True)
        with open(raw_archive_path, "w", encoding="utf-8") as af:
            json.dump({
                "repo": repo,
                "t0": t0_iso,
                "prompt_profile": prompt_profile,
                "prompt_sha256": prompt_sha256,
                "pinned_params": {
                    "model": MERCURY_MODEL,
                    "temperature": MERCURY_TEMPERATURE,
                    "reasoning_effort": MERCURY_REASONING_EFFORT,
                    "max_tokens": MERCURY_MAX_TOKENS,
                },
                "tokens": token_stats,
                "attempts": attempts_log,
                "verified_count": len(verified),
                "verifier_rejected_count": len(rejected),
                "verifier_rejections": rejected,
            }, af, indent=2)

    return {
        "system": "S4_llm_mercury3",
        "repo": repo,
        "t0": t0_iso,
        "prompt_profile": prompt_profile,
        "prompt_sha256": prompt_sha256,
        "attempts_count": len(attempts_log),
        "verifier_rejected_count": len(rejected),
        "tokens": token_stats,
        "model_meta": resp_meta,
        "top_findings": verified,
        "verifier_rejections": rejected,
    }
