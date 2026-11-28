"""
Pure, deterministic point-in-time reconstruction and outcome extraction functions.

All timestamp comparisons convert ISO strings to timezone-aware UTC datetimes
to avoid naive string comparison bugs across `+00:00`, `Z`, or offsets.
"""

import datetime
from typing import Any, Dict, List, Optional, Tuple

from replay.models import (
    MAINT_ASSOC,
    MAX_BODY_CHARS,
    MAX_BODY_CHARS_FALLBACK,
    MAX_COMMENT_CHARS,
    MAX_COMMENTS_FALLBACK,
    MAX_COMMENTS_RECENT,
    MAX_LABELS,
    MAX_OPEN_ITEMS,
    MAX_PROMPT_INPUT_TOKENS,
    MAX_TITLE_CHARS,
    PROVENANCE_EXACT,
    PROVENANCE_RECONSTRUCTED,
    PROVENANCE_TAINTED,
    is_bot_actor,
    truncate_text,
)


def parse_ts(ts: str) -> datetime.datetime:
    """Parse ISO-8601 timestamp into UTC-aware datetime."""
    dt = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def replay_lifecycle_state_at_t0(
    created_at: str,
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
) -> Tuple[str, List[str]]:
    """
    Replay ClosedEvent, ReopenedEvent, and MergedEvent strictly <= T0.
    Returns (state_at_t0, mutations_inverted).
    """
    if parse_ts(created_at) > t0:
        return "not_created", []

    relevant = [
        ev for ev in timeline_events
        if ev.get("__typename") in ("ClosedEvent", "ReopenedEvent", "MergedEvent")
        and ev.get("createdAt")
    ]
    relevant.sort(key=lambda e: parse_ts(e["createdAt"]))

    state = "open"
    post_t0_transitions: List[str] = []
    for ev in relevant:
        ev_ts = parse_ts(ev["createdAt"])
        et = ev["__typename"]
        if ev_ts <= t0:
            if et == "ClosedEvent":
                state = "closed"
            elif et == "ReopenedEvent":
                state = "open"
            elif et == "MergedEvent":
                state = "merged"
        else:
            post_t0_transitions.append(f"post_t0_{et}")

    return state, post_t0_transitions


def invert_draft_state_at_t0(
    current_is_draft: bool,
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
) -> Tuple[bool, List[str]]:
    """Invert post-T0 ConvertToDraftEvent / ReadyForReviewEvent newest-to-oldest."""
    post_events = [
        ev for ev in timeline_events
        if ev.get("__typename") in ("ConvertToDraftEvent", "ReadyForReviewEvent")
        and ev.get("createdAt")
        and parse_ts(ev["createdAt"]) > t0
    ]
    post_events.sort(key=lambda e: parse_ts(e["createdAt"]), reverse=True)

    is_draft = current_is_draft
    inverted: List[str] = []
    for ev in post_events:
        if ev["__typename"] == "ConvertToDraftEvent":
            is_draft = False
            inverted.append("inverted_post_t0_ConvertToDraftEvent")
        elif ev["__typename"] == "ReadyForReviewEvent":
            is_draft = True
            inverted.append("inverted_post_t0_ReadyForReviewEvent")
    return is_draft, inverted


def invert_title_renames_at_t0(
    current_title: str,
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
) -> Tuple[str, List[str], bool]:
    """
    Invert post-T0 RenamedTitleEvent transitions newest-to-oldest.
    Returns (title_at_t0, mutations_inverted, chain_broken).
    """
    renames = [
        ev for ev in timeline_events
        if ev.get("__typename") in ("RenamedTitleEvent", "RenamedEvent")
        and ev.get("createdAt")
        and parse_ts(ev["createdAt"]) > t0
    ]
    renames.sort(key=lambda e: parse_ts(e["createdAt"]), reverse=True)

    title = current_title
    inverted: List[str] = []
    for ev in renames:
        cur = ev.get("currentTitle")
        prev = ev.get("previousTitle")
        if prev is None or cur is None or title != cur:
            return title, inverted, True
        title = prev
        inverted.append("inverted_post_t0_RenamedTitleEvent")
    return title, inverted, False


def _edit_ts_str(edit: Dict[str, Any]) -> Optional[str]:
    """Return edit timestamp (`editedAt`, falling back to `createdAt`)."""
    return edit.get("editedAt") or edit.get("createdAt")


def recover_body_at_t0(
    current_body: str,
    created_at: str,
    edits: List[Dict[str, Any]],
    edits_truncated: bool,
    t0: datetime.datetime,
) -> Tuple[str, List[str], bool]:
    """
    Recover body text active at T0 using GitHub GraphQL userContentEdits.
    `userContentEdits` nodes store full revision text sorted newest->oldest with `editedAt`.
    Returns (body_at_t0, mutations_inverted, is_tainted).
    """
    if edits_truncated:
        return current_body or "", [], True
    if not edits:
        return current_body or "", [], False

    # Any deleted edit or missing timestamp taints recovery
    for ed in edits:
        if ed.get("deletedAt") is not None or not _edit_ts_str(ed):
            return current_body or "", [], True

    post_edits = [ed for ed in edits if parse_ts(_edit_ts_str(ed)) > t0]
    if not post_edits:
        return current_body or "", [], False

    pre_edits = [ed for ed in edits if parse_ts(_edit_ts_str(ed)) <= t0]
    if not pre_edits:
        return current_body or "", [], True

    # Pick the revision with the largest edit timestamp <= T0
    latest_pre = max(pre_edits, key=lambda e: parse_ts(_edit_ts_str(e)))
    if latest_pre.get("diff") is None:
        return current_body or "", [], True

    return latest_pre["diff"], ["reverted_post_t0_userContentEdits"], False


def _recover_item_body_at_t0(
    item: Dict[str, Any],
    created_at: str,
    t0: datetime.datetime,
) -> Tuple[str, bool, bool]:
    """Extract edit connection/list from comment or review and recover body at T0."""
    edits_conn = item.get("userContentEdits")
    if isinstance(edits_conn, dict):
        edits = edits_conn.get("nodes") or []
        pi = edits_conn.get("pageInfo") or {}
        total_cnt = edits_conn.get("totalCount")
        edits_truncated = bool(
            pi.get("hasNextPage")
            or pi.get("hasPreviousPage")
            or (total_cnt is not None and int(total_cnt) > len(edits))
        )
    else:
        edits = item.get("edits") or []
        edits_truncated = False

    body = item.get("body") or ""
    if not edits and not edits_truncated:
        return body, False, False

    recovered, muts, tainted = recover_body_at_t0(body, created_at, edits, edits_truncated, t0)
    return recovered, bool(muts), tainted


def _dismissal_has_identifiers(ev: Dict[str, Any]) -> bool:
    """Return True if a ReviewDismissedEvent carries identifying fields for its review."""
    ev_rev = ev.get("review")
    if not isinstance(ev_rev, dict):
        return False
    return any(ev_rev.get(k) is not None for k in ("id", "databaseId", "url"))


def _dismissal_matches_review(ev: Dict[str, Any], rv: Dict[str, Any]) -> bool:
    """Match a ReviewDismissedEvent against a PullRequestReview node."""
    ev_rev = ev.get("review")
    if not isinstance(ev_rev, dict):
        return False
    for key in ("id", "databaseId", "url"):
        ev_val = ev_rev.get(key)
        rv_val = rv.get(key)
        if ev_val is not None and rv_val is not None and ev_val == rv_val:
            return True
    ev_url = ev_rev.get("url")
    rv_dbid = rv.get("databaseId")
    if isinstance(ev_url, str) and rv_dbid is not None and ev_url.endswith(f"#pullrequestreview-{rv_dbid}"):
        return True
    return False


def replay_labels_at_t0(
    current_labels: List[str],
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
) -> Tuple[List[str], List[str], bool]:
    """
    Reconstruct label set at T0.
    If no LabeledEvent/UnlabeledEvent occurred > T0, return current_labels exactly.
    Otherwise replay LabeledEvent/UnlabeledEvent <= T0 chronologically and also
    record whether a post-T0 label event was inverted.
    """
    label_events = [
        ev for ev in timeline_events
        if ev.get("__typename") in ("LabeledEvent", "UnlabeledEvent")
        and ev.get("createdAt")
    ]
    post_label_events = [ev for ev in label_events if parse_ts(ev["createdAt"]) > t0]
    if not post_label_events:
        return sorted(set(current_labels)), [], False

    # Replay pre-T0 events chronologically
    pre_events = sorted(
        [ev for ev in label_events if parse_ts(ev["createdAt"]) <= t0],
        key=lambda e: parse_ts(e["createdAt"]),
    )
    active = set()
    for ev in pre_events:
        lbl = (ev.get("label") or {}).get("name")
        if not lbl:
            continue
        if ev["__typename"] == "LabeledEvent":
            active.add(lbl)
        elif ev["__typename"] == "UnlabeledEvent":
            active.discard(lbl)

    return sorted(active), [f"replayed_{len(post_label_events)}_post_t0_label_events"], False


_RESTORABLE_REVIEW_STATES = {"APPROVED", "CHANGES_REQUESTED", "COMMENTED"}


def filter_comments_and_reviews_at_t0(
    comments: List[Dict[str, Any]],
    reviews: List[Dict[str, Any]],
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
    *,
    trusted_pre_t0_only: bool = False,
    mutations_out: Optional[List[str]] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], bool]:
    """
    Filter issue comments and PR reviews strictly <= T0, checking for deleted comments,
    post-T0 edited comments/reviews, and post-T0 PR review dismissals.
    """
    # Check deleted comment events occurring post-T0 (or without createdAt timestamp)
    for ev in timeline_events:
        if ev.get("__typename") == "CommentDeletedEvent":
            ca = ev.get("createdAt")
            if not ca or parse_ts(ca) > t0:
                return [], [], True

    dismissal_events = [
        ev for ev in timeline_events if ev.get("__typename") == "ReviewDismissedEvent"
    ]
    for ev in dismissal_events:
        if not ev.get("createdAt"):
            return [], [], True

    valid_comments: List[Dict[str, Any]] = []
    for cm in comments:
        ca = cm.get("createdAt") or cm.get("created_at")
        if not ca or parse_ts(ca) > t0:
            continue
        body, was_reverted, tainted = _recover_item_body_at_t0(cm, ca, t0)
        if tainted:
            return [], [], True
        if was_reverted and mutations_out is not None:
            mutations_out.append("reverted_post_t0_comment_edit")
        author_obj = cm.get("author") if isinstance(cm.get("author"), dict) else {"login": cm.get("author")}
        valid_comments.append({
            "id": cm.get("databaseId") or cm.get("id"),
            "author": author_obj.get("login"),
            "user_type": author_obj.get("__typename") or author_obj.get("type") or "User",
            "author_association": cm.get("authorAssociation") or cm.get("author_association"),
            "created_at": ca,
            "body": body,
        })

    pre_reviews: List[Tuple[Dict[str, Any], str]] = []
    post_reviews: List[Dict[str, Any]] = []
    for rv in reviews:
        sa = rv.get("submittedAt") or rv.get("submitted_at")
        state = rv.get("state")
        if not sa or state == "PENDING":
            continue
        if parse_ts(sa) > t0:
            post_reviews.append(rv)
            continue
        pre_reviews.append((rv, sa))

    has_post_t0_reviews = bool(post_reviews)
    idless_dismissals = [ev for ev in dismissal_events if not _dismissal_has_identifiers(ev)]
    unmatched_dismissed_pre = [
        rv for rv, _ in pre_reviews
        if rv.get("state") == "DISMISSED"
        and not any(_dismissal_matches_review(ev, rv) for ev in dismissal_events)
    ]
    used_idless = False
    if (
        len(unmatched_dismissed_pre) == 1
        and len(idless_dismissals) == 1
        and not has_post_t0_reviews
        and not trusted_pre_t0_only
    ):
        used_idless = True

    # Any post-T0 dismissal that cannot be attributed to a known pre-T0 or post-T0 review taints
    for ev in dismissal_events:
        if parse_ts(ev["createdAt"]) > t0:
            matches_known = any(_dismissal_matches_review(ev, rv) for rv, _ in pre_reviews) or any(
                _dismissal_matches_review(ev, rv) for rv in post_reviews
            )
            if not matches_known and not (used_idless and ev in idless_dismissals):
                return [], [], True

    valid_reviews: List[Dict[str, Any]] = []
    for rv, sa in pre_reviews:
        body, was_reverted, tainted = _recover_item_body_at_t0(rv, sa, t0)
        if tainted:
            return [], [], True
        if was_reverted and mutations_out is not None:
            mutations_out.append("reverted_post_t0_review_edit")

        state = rv.get("state")
        matched_dismissals = sorted(
            [ev for ev in dismissal_events if _dismissal_matches_review(ev, rv)],
            key=lambda ev: parse_ts(ev["createdAt"]),
        )
        if not matched_dismissals and state == "DISMISSED" and used_idless and rv in unmatched_dismissed_pre:
            matched_dismissals = idless_dismissals

        if matched_dismissals:
            pre_dis = [ev for ev in matched_dismissals if parse_ts(ev["createdAt"]) <= t0]
            post_dis = [ev for ev in matched_dismissals if parse_ts(ev["createdAt"]) > t0]
            if pre_dis:
                state = "DISMISSED"
            else:
                prev_state = post_dis[0].get("previousReviewState")
                if prev_state in _RESTORABLE_REVIEW_STATES:
                    state = prev_state
                    if mutations_out is not None:
                        mutations_out.append("inverted_post_t0_ReviewDismissedEvent")
                else:
                    return [], [], True
        elif state == "DISMISSED" and not trusted_pre_t0_only:
            return [], [], True

        author_obj = rv.get("author") if isinstance(rv.get("author"), dict) else {"login": rv.get("author")}
        valid_reviews.append({
            "id": rv.get("databaseId") or rv.get("id"),
            "author": author_obj.get("login"),
            "user_type": author_obj.get("__typename") or author_obj.get("type") or "User",
            "author_association": rv.get("authorAssociation") or rv.get("author_association"),
            "submitted_at": sa,
            "state": state,
            "body": body,
        })

    return valid_comments, valid_reviews, False


def resolve_pr_head_sha_at_t0(
    current_head_sha: str,
    commits: List[Dict[str, Any]],
    timeline_events: List[Dict[str, Any]],
    t0: datetime.datetime,
) -> Tuple[Optional[str], List[str], bool]:
    """
    Resolve PR head SHA active at T0.
    - If no post-T0 commits and no post-T0 force pushes occurred, return current_head_sha.
    - If post-T0 force pushes occurred, the earliest post-T0 HeadRefForcePushedEvent's
      `beforeCommit.oid` recovers the SHA right before that force-push (provided no normal
      PullRequestCommit occurred between T0 and that force push, or we take the latest
      pre-T0 commit when no force-push rewrote history).
    Returns (head_sha_at_t0, mutations_inverted, is_tainted).
    """
    post_force_pushes = sorted(
        [
            ev for ev in timeline_events
            if ev.get("__typename") == "HeadRefForcePushedEvent"
            and ev.get("createdAt")
            and parse_ts(ev["createdAt"]) > t0
        ],
        key=lambda e: parse_ts(e["createdAt"]),
    )

    if post_force_pushes:
        first_fp = post_force_pushes[0]
        before = first_fp.get("beforeCommit") or {}
        before_oid = before.get("oid")
        if not before_oid:
            return None, [], True
        # Only reject when pushedDate proves a separate push happened strictly between T0 and fp_ts.
        # Do NOT use local committedDate here: force-pushed/rebased commits inherit committedDate < fp_ts.
        fp_ts = parse_ts(first_fp["createdAt"])
        commits_between = [
            c for c in commits
            if c.get("pushedDate") and t0 < parse_ts(c["pushedDate"]) < fp_ts
        ]
        if commits_between:
            return None, [], True
        return before_oid, [f"inverted_post_t0_force_push_to_{before_oid[:7]}"], False

    # Check if normal commits were added after T0 without force push
    post_commits = [
        c for c in commits
        if c.get("pushedDate") and parse_ts(c["pushedDate"]) > t0
        or (not c.get("pushedDate") and c.get("committedDate") and parse_ts(c["committedDate"]) > t0)
    ]
    if not post_commits:
        return current_head_sha, [], False

    pre_commits = sorted(
        [
            c for c in commits
            if (c.get("pushedDate") and parse_ts(c["pushedDate"]) <= t0)
            or (not c.get("pushedDate") and c.get("committedDate") and parse_ts(c["committedDate"]) <= t0)
        ],
        key=lambda c: parse_ts(c.get("pushedDate") or c["committedDate"]),
    )
    if not pre_commits:
        return None, [], True

    sha = pre_commits[-1].get("oid")
    return sha, [f"reverted_{len(post_commits)}_post_t0_commits_to_{sha[:7]}"], False


def extract_outcomes_in_window(
    items_with_history: List[Dict[str, Any]],
    t0: datetime.datetime,
    window_days: int = 30,
) -> Dict[str, Any]:
    """
    Extract Tier A (Substantive) and Tier B (Housekeeping) maintainer interventions
    strictly in (T0, T0 + window_days], excluding bots, self-actions, and external noise.
    """
    t_end = t0 + datetime.timedelta(days=window_days)
    actions_by_item: Dict[str, List[Dict[str, Any]]] = {}
    tier_a_items = set()
    tier_b_items = set()

    for item in items_with_history:
        num = item["number"]
        ia = (item.get("author") or "").lower()
        item_actions: List[Dict[str, Any]] = []

        # 1. PR Merge
        ma = item.get("merged_at")
        if ma and t0 < parse_ts(ma) <= t_end:
            mb = item.get("merged_by") or {}
            if not is_bot_actor(mb) and (mb.get("login") or "").lower() != ia:
                item_actions.append({
                    "action_type": "PR_MERGED",
                    "tier": "A",
                    "weight": 2,
                    "actor": mb.get("login"),
                    "timestamp": ma,
                })

        # 2. PR Reviews
        for rv in item.get("all_reviews", []):
            sa = rv.get("submitted_at")
            au = rv.get("author_obj") or {"login": rv.get("author"), "__typename": rv.get("user_type")}
            if sa and t0 < parse_ts(sa) <= t_end and rv.get("author_association") in MAINT_ASSOC:
                if not is_bot_actor(au) and (au.get("login") or "").lower() != ia:
                    st = rv.get("state")
                    body_len = len((rv.get("body") or "").strip())
                    if st in ("APPROVED", "CHANGES_REQUESTED") or body_len >= 50:
                        item_actions.append({
                            "action_type": f"PR_REVIEW_{st}",
                            "tier": "A",
                            "weight": 2 if st in ("APPROVED", "CHANGES_REQUESTED") else 1,
                            "actor": au.get("login"),
                            "timestamp": sa,
                        })
                    elif st != "PENDING":
                        item_actions.append({
                            "action_type": f"PR_REVIEW_{st}_SHORT",
                            "tier": "B",
                            "weight": 0,
                            "actor": au.get("login"),
                            "timestamp": sa,
                        })

        # 3. Comments
        for cm in item.get("all_comments", []):
            ca = cm.get("created_at")
            au = cm.get("author_obj") or {"login": cm.get("author"), "__typename": cm.get("user_type")}
            if ca and t0 < parse_ts(ca) <= t_end and cm.get("author_association") in MAINT_ASSOC:
                if not is_bot_actor(au) and (au.get("login") or "").lower() != ia:
                    if len((cm.get("body") or "").strip()) >= 50:
                        item_actions.append({
                            "action_type": "MAINTAINER_COMMENT_SUBSTANTIVE",
                            "tier": "A",
                            "weight": 1,
                            "actor": au.get("login"),
                            "timestamp": ca,
                        })
                    else:
                        item_actions.append({
                            "action_type": "MAINTAINER_COMMENT_SHORT",
                            "tier": "B",
                            "weight": 0,
                            "actor": au.get("login"),
                            "timestamp": ca,
                        })

        # 4. Timeline Events (Closed, MarkedAsDuplicate, Labeled)
        for ev in item.get("timeline_events", []):
            ec = ev.get("createdAt")
            if not ec or not (t0 < parse_ts(ec) <= t_end):
                continue
            ac = ev.get("actor") or {}
            et = ev.get("__typename")
            if is_bot_actor(ac) or (ac.get("login") or "").lower() == ia:
                continue
            if et == "MarkedAsDuplicateEvent":
                item_actions.append({
                    "action_type": "MARKED_DUPLICATE",
                    "tier": "A",
                    "weight": 2,
                    "actor": ac.get("login"),
                    "timestamp": ec,
                })
            elif et == "ClosedEvent":
                if ev.get("stateReason") == "COMPLETED":
                    item_actions.append({
                        "action_type": "ISSUE_CLOSED_COMPLETED",
                        "tier": "A",
                        "weight": 2,
                        "actor": ac.get("login"),
                        "timestamp": ec,
                    })
                else:
                    item_actions.append({
                        "action_type": f"ISSUE_CLOSED_{ev.get('stateReason') or 'OTHER'}",
                        "tier": "B",
                        "weight": 0,
                        "actor": ac.get("login"),
                        "timestamp": ec,
                    })
            elif et in ("LabeledEvent", "UnlabeledEvent"):
                item_actions.append({
                    "action_type": "TRIAGE_LABEL",
                    "tier": "B",
                    "weight": 0,
                    "actor": ac.get("login"),
                    "timestamp": ec,
                })

        if item_actions:
            actions_by_item[str(num)] = item_actions
            if any(a["tier"] == "A" for a in item_actions):
                tier_a_items.add(num)
            elif any(a["tier"] == "B" for a in item_actions):
                tier_b_items.add(num)

    return {
        "window_days": window_days,
        "tier_a_acted_numbers": sorted(tier_a_items),
        "tier_b_only_numbers": sorted(tier_b_items),
        "actions_by_item": actions_by_item,
    }


def apply_shared_input_digest(
    clean_open_items: List[Dict[str, Any]],
    t0: datetime.datetime,
    body_chars: int = MAX_BODY_CHARS,
    recent_comments: int = MAX_COMMENTS_RECENT,
) -> List[Dict[str, Any]]:
    """
    Apply Amendment 3 §3 Shared Deterministic Input Contract across all systems.
    Sorts clean open items by (-updated_at_at_t0, number), caps at MAX_OPEN_ITEMS,
    and truncates fields deterministically. Enforces 120k input token ceiling.
    """
    sorted_items = sorted(
        clean_open_items,
        key=lambda x: (parse_ts(x["updated_at_at_t0"]), -x["number"]),
        reverse=True,
    )[:MAX_OPEN_ITEMS]

    digest: List[Dict[str, Any]] = []
    for it in sorted_items:
        comments = sorted(it.get("comments_at_t0") or [], key=lambda c: parse_ts(c["created_at"]))
        reviews = sorted(it.get("reviews_at_t0") or [], key=lambda r: parse_ts(r["submitted_at"]))
        combined_thread = [
            {"kind": "comment", "author": c.get("author"), "assoc": c.get("author_association"), "at": c.get("created_at"), "body": truncate_text(c.get("body"), MAX_COMMENT_CHARS)}
            for c in comments
        ] + [
            {"kind": f"review:{r.get('state')}", "author": r.get("author"), "assoc": r.get("author_association"), "at": r.get("submitted_at"), "body": truncate_text(r.get("body"), MAX_COMMENT_CHARS)}
            for r in reviews
        ]
        combined_thread.sort(key=lambda t: parse_ts(t["at"]))
        recent_thread = combined_thread[-recent_comments:] if recent_comments > 0 else []

        checks = it.get("pr_checks_at_t0") or []
        failing = [c["name"] for c in checks if c.get("conclusion") in ("failure", "timed_out", "action_required", "startup_failure", "cancelled")]
        pending = sum(1 for c in checks if c.get("status") != "completed")
        passing = sum(1 for c in checks if c.get("conclusion") == "success")

        maint_replies = [
            t for t in combined_thread
            if t.get("assoc") in MAINT_ASSOC and not is_bot_actor({"login": t.get("author")})
        ]
        last_maint_at = maint_replies[-1]["at"] if maint_replies else None
        days_since_maint = max(0, (t0 - parse_ts(last_maint_at)).days) if last_maint_at else None

        digest.append({
            "number": it["number"],
            "type": it["type"],
            "state_at_t0": it["state_at_t0"],
            "is_draft_at_t0": it.get("is_draft_at_t0", False),
            "title_at_t0": truncate_text(it["title_at_t0"], MAX_TITLE_CHARS),
            "body_at_t0": truncate_text(it["body_at_t0"], body_chars),
            "author": it.get("author"),
            "author_association": it.get("author_association"),
            "created_at": it["created_at"],
            "updated_at_at_t0": it["updated_at_at_t0"],
            "days_since_update_at_t0": max(0, (t0 - parse_ts(it["updated_at_at_t0"])).days),
            "days_since_last_maintainer_reply_at_t0": days_since_maint,
            "labels_at_t0": (it.get("labels_at_t0") or [])[:MAX_LABELS],
            "total_comment_count_at_t0": len(comments),
            "recent_thread_at_t0": recent_thread,
            "pr_checks_summary_at_t0": {
                "total": len(checks),
                "passing": passing,
                "pending": pending,
                "failing_count": len(failing),
                "failing_names": failing[:5],
            } if it["type"] == "pull_request" else None,
            "url": it["url"],
        })

    # Approximate token check (~4 chars/token) -> trigger deterministic fallback if > 120k tokens
    est_tokens = sum(len(str(item)) for item in digest) // 4
    if est_tokens > MAX_PROMPT_INPUT_TOKENS and (body_chars > MAX_BODY_CHARS_FALLBACK or recent_comments > MAX_COMMENTS_FALLBACK):
        return apply_shared_input_digest(
            clean_open_items,
            t0,
            body_chars=MAX_BODY_CHARS_FALLBACK,
            recent_comments=MAX_COMMENTS_FALLBACK,
        )
    return digest
