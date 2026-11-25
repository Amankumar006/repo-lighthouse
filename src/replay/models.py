"""
Shared constants, frozen cutoff schedules, truncation limits, and actor/bot
classification helpers for historical snapshot reconstruction.
"""

from typing import Any, Dict, List, Optional

PROVENANCE_EXACT = "EXACT"
PROVENANCE_RECONSTRUCTED = "RECONSTRUCTED"
PROVENANCE_TAINTED = "TAINTED_EXCLUDED"

# Shared Deterministic Input Contract (Protocol Amendment 3 §3)
MAX_OPEN_ITEMS = 500
MAX_TITLE_CHARS = 200
MAX_BODY_CHARS = 600
MAX_BODY_CHARS_FALLBACK = 300
MAX_COMMENTS_RECENT = 3
MAX_COMMENTS_FALLBACK = 1
MAX_COMMENT_CHARS = 300
MAX_LABELS = 15
MAX_PROMPT_INPUT_TOKENS = 120_000

# Locked Cutoff Schedules (Protocol Amendment 3 §3)
LOCKED_T_DEV: Dict[str, str] = {
    "T_dev_1": "2026-01-15T00:00:00Z",
    "T_dev_2": "2026-02-15T00:00:00Z",
}

LOCKED_T_EVAL: Dict[str, str] = {
    "T_eval_1": "2026-05-15T00:00:00Z",
    "T_eval_2": "2026-06-15T00:00:00Z",
    "T_eval_3": "2026-07-16T00:00:00Z",
    "T_eval_4": "2026-08-16T00:00:00Z",
    "T_eval_5": "2026-09-16T00:00:00Z",
    "T_eval_6": "2026-10-17T00:00:00Z",
}

MAINT_ASSOC = {"OWNER", "MEMBER", "COLLABORATOR"}

KNOWN_BOTS = {
    "helioadditivebot",
    "dependabot",
    "dependabot-preview",
    "renovate",
    "codecov",
    "pre-commit-ci",
    "github-actions",
    "lock-threads",
    "allcontributors",
    "stale",
    "mergify",
    "crowdin-bot",
    "eslintbot",
    "caddy-bot",
    "remotion-bot",
    "bot",
}


def is_bot_actor(actor_obj: Optional[Dict[str, Any]], app_obj: Optional[Dict[str, Any]] = None) -> bool:
    """Return True if actor or app attribution reflects an automated bot/app."""
    if app_obj:
        return True
    if not actor_obj:
        return True
    if actor_obj.get("__typename") in ("Bot", "Organization"):
        return True
    if actor_obj.get("type") in ("Bot", "Organization"):
        return True
    login = (actor_obj.get("login") or "").lower()
    if not login or login.endswith("[bot]") or login in KNOWN_BOTS:
        return True
    return False


def truncate_text(text: Optional[str], max_chars: int) -> str:
    """Deterministically truncate text to max_chars with explicit truncation marker."""
    if not text:
        return ""
    if len(text) <= max_chars:
        return text
    marker = " ...[TRUNCATED]"
    if max_chars <= len(marker):
        return text[:max_chars]
    return text[: max_chars - len(marker)] + marker
