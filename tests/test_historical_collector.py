"""
Unit tests for pure point-in-time historical reconstruction, anti-leakage inversion,
bot/self-action filtering, Tier A stratification, and shared input truncation.
"""

import datetime
import os
import sys

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from replay.models import PROVENANCE_TAINTED, is_bot_actor
from replay.reconstructor import (
    apply_shared_input_digest,
    extract_outcomes_in_window,
    filter_comments_and_reviews_at_t0,
    invert_draft_state_at_t0,
    invert_title_renames_at_t0,
    parse_ts,
    recover_body_at_t0,
    replay_labels_at_t0,
    replay_lifecycle_state_at_t0,
    resolve_pr_head_sha_at_t0,
)

T0 = parse_ts("2026-05-15T00:00:00Z")


def test_lifecycle_replay_closed_reopened_closed_post_t0():
    """Item open at T0 then closed post-T0 (like Loguru #1548) must reconstruct as open."""
    events = [
        {"__typename": "ClosedEvent", "createdAt": "2026-05-20T10:00:00Z"},
    ]
    state, muts = replay_lifecycle_state_at_t0("2026-05-14T23:00:00Z", events, T0)
    assert state == "open"
    assert muts == ["post_t0_ClosedEvent"]

    # Closed before T0, reopened before T0, closed after T0 -> open at T0
    events2 = [
        {"__typename": "ClosedEvent", "createdAt": "2026-05-01T10:00:00Z"},
        {"__typename": "ReopenedEvent", "createdAt": "2026-05-10T10:00:00Z"},
        {"__typename": "ClosedEvent", "createdAt": "2026-05-25T10:00:00Z"},
    ]
    state2, _ = replay_lifecycle_state_at_t0("2026-04-01T00:00:00Z", events2, T0)
    assert state2 == "open"


def test_title_rename_inversion_blocks_rejected_ai_leak():
    """Post-T0 '[rejected AI]' prefix rename must invert cleanly to original T0 title."""
    events = [
        {
            "__typename": "RenamedTitleEvent",
            "createdAt": "2026-05-18T12:00:00Z",
            "previousTitle": "Fix session cookie serialization",
            "currentTitle": "[rejected AI] Fix session cookie serialization",
        }
    ]
    title, muts, broken = invert_title_renames_at_t0("[rejected AI] Fix session cookie serialization", events, T0)
    assert not broken
    assert title == "Fix session cookie serialization"
    assert muts == ["inverted_post_t0_RenamedTitleEvent"]


def test_user_content_edits_newest_to_oldest_and_deleted_taint():
    """userContentEdits stores snapshots newest->oldest; select latest editedAt <= T0."""
    edits = [
        {"editedAt": "2026-05-20T09:00:00Z", "deletedAt": None, "diff": "Post-T0 edited body"},
        {"editedAt": "2026-05-10T09:00:00Z", "deletedAt": None, "diff": "Active body at T0"},
        {"editedAt": "2026-05-01T09:00:00Z", "deletedAt": None, "diff": "Initial body"},
    ]
    body, muts, tainted = recover_body_at_t0("Post-T0 edited body", "2026-05-01T09:00:00Z", edits, False, T0)
    assert not tainted
    assert body == "Active body at T0"
    assert muts == ["reverted_post_t0_userContentEdits"]

    # Redacted edit triggers taint
    edits_redacted = [
        {"editedAt": "2026-05-20T09:00:00Z", "deletedAt": "2026-05-21T00:00:00Z", "diff": None},
        {"editedAt": "2026-05-01T09:00:00Z", "deletedAt": None, "diff": "Initial"},
    ]
    _, _, tainted2 = recover_body_at_t0("x", "2026-05-01T09:00:00Z", edits_redacted, False, T0)
    assert tainted2


def test_label_and_draft_replay():
    tl = [
        {"__typename": "LabeledEvent", "createdAt": "2026-05-02T00:00:00Z", "label": {"name": "bug"}},
        {"__typename": "LabeledEvent", "createdAt": "2026-05-20T00:00:00Z", "label": {"name": "enhancement"}},
        {"__typename": "ReadyForReviewEvent", "createdAt": "2026-05-19T00:00:00Z"},
    ]
    labels, muts, tainted = replay_labels_at_t0(["bug", "enhancement"], tl, T0)
    assert not tainted
    assert labels == ["bug"]
    assert len(muts) == 1

    is_draft, d_muts = invert_draft_state_at_t0(False, tl, T0)
    assert is_draft is True
    assert d_muts == ["inverted_post_t0_ReadyForReviewEvent"]


def test_pr_head_sha_force_push_and_deleted_comment_taint():
    tl_fp = [
        {
            "__typename": "HeadRefForcePushedEvent",
            "createdAt": "2026-05-18T10:00:00Z",
            "beforeCommit": {"oid": "abc1234567890"},
        }
    ]
    # Rebased/force-pushed commit always has committedDate < fp_ts and pushedDate=None
    rebased_commits = [
        {"oid": "def999999", "committedDate": "2026-05-18T09:45:00Z", "pushedDate": None},
    ]
    sha, muts, tainted = resolve_pr_head_sha_at_t0("newsha999", rebased_commits, tl_fp, T0)
    assert not tainted
    assert sha == "abc1234567890"

    # Separate intervening push WITH pushedDate in (t0, fp_ts) MUST taint
    intervening_commits = [
        {"oid": "mid111111", "committedDate": "2026-05-17T08:00:00Z", "pushedDate": "2026-05-17T09:00:00Z"},
    ]
    _, _, tainted_mid = resolve_pr_head_sha_at_t0("newsha999", intervening_commits, tl_fp, T0)
    assert tainted_mid

    _, _, thread_tainted = filter_comments_and_reviews_at_t0([], [], [{"__typename": "CommentDeletedEvent"}], T0)
    assert thread_tainted

    _, _, pre_deleted_tainted = filter_comments_and_reviews_at_t0([], [], [{"__typename": "CommentDeletedEvent", "createdAt": "2026-04-01T00:00:00Z"}], T0)
    assert not pre_deleted_tainted

    _, _, post_deleted_tainted = filter_comments_and_reviews_at_t0([], [], [{"__typename": "CommentDeletedEvent", "createdAt": "2026-05-20T00:00:00Z"}], T0)
    assert post_deleted_tainted


def test_outcome_stratification_excludes_bots_self_and_external_reviews():
    items = [
        {
            "number": 10,
            "author": "ext_user",
            "merged_at": None,
            "merged_by": None,
            "all_comments": [
                # HelioAdditiveBot disguised as User -> MUST exclude
                {"created_at": "2026-05-18T00:00:00Z", "body": "Benchmark results " * 10, "author_association": "NONE", "author_obj": {"login": "HelioAdditiveBot", "__typename": "User"}},
                # Author self-comment -> MUST exclude
                {"created_at": "2026-05-19T00:00:00Z", "body": "Update from me " * 10, "author_association": "OWNER", "author_obj": {"login": "ext_user", "__typename": "User"}},
                # Short maintainer ping <50 chars -> Tier B only
                {"created_at": "2026-05-20T00:00:00Z", "body": "ping", "author_association": "MEMBER", "author_obj": {"login": "maint1", "__typename": "User"}},
            ],
            "all_reviews": [
                # External unsolicited review (like sumank-cse on Flask) -> MUST exclude
                {"submitted_at": "2026-05-21T00:00:00Z", "state": "COMMENTED", "body": "LGTM! " * 20, "author_association": "NONE", "author_obj": {"login": "sumank-cse", "__typename": "User"}},
            ],
            "timeline_events": [],
        },
        {
            "number": 20,
            "author": "contrib",
            "merged_at": "2026-05-22T00:00:00Z",
            "merged_by": {"login": "maint1", "__typename": "User"},
            "all_comments": [],
            "all_reviews": [],
            "timeline_events": [],
        },
    ]
    out = extract_outcomes_in_window(items, T0, window_days=30)
    assert out["tier_a_acted_numbers"] == [20]
    assert out["tier_b_only_numbers"] == [10]
    assert is_bot_actor({"login": "HelioAdditiveBot", "__typename": "User"})


def test_shared_input_digest_deterministic_truncation():
    items = [
        {
            "number": 5,
            "type": "issue",
            "state_at_t0": "open",
            "is_draft_at_t0": False,
            "title_at_t0": "T" * 250,
            "body_at_t0": "B" * 900,
            "author": "u1",
            "author_association": "NONE",
            "created_at": "2026-05-01T00:00:00Z",
            "updated_at_at_t0": "2026-05-10T00:00:00Z",
            "labels_at_t0": ["bug"],
            "comments_at_t0": [
                {"id": i, "author": "u", "author_association": "NONE", "created_at": f"2026-05-0{i+1}T00:00:00Z", "body": "C" * 500}
                for i in range(5)
            ],
            "reviews_at_t0": None,
            "pr_checks_at_t0": None,
            "url": "https://github.com/o/r/issues/5",
        }
    ]
    digest = apply_shared_input_digest(items, T0)
    assert len(digest) == 1
    d0 = digest[0]
    assert len(d0["title_at_t0"]) == 200
    assert len(d0["body_at_t0"]) == 600
    assert d0["total_comment_count_at_t0"] == 5
    assert len(d0["recent_thread_at_t0"]) == 3
    assert len(d0["recent_thread_at_t0"][0]["body"]) == 300


def test_search_numbers_splits_on_high_issue_count():
    from replay.collector import _search_numbers

    class FakeClient:
        def __init__(self):
            self.queries = []

        def graphql(self, q, vars_dict):
            query_str = vars_dict["q"]
            self.queries.append(query_str)
            if " is:issue" not in query_str and " is:pr" not in query_str:
                return {"search": {"issueCount": 980, "pageInfo": {"hasNextPage": False}, "nodes": []}}
            num = 1 if " is:issue" in query_str else 2
            return {
                "search": {
                    "issueCount": 1,
                    "pageInfo": {"hasNextPage": False},
                    "nodes": [{"number": num, "createdAt": "2026-05-01T00:00:00Z", "updatedAt": "2026-05-02T00:00:00Z"}],
                }
            }

    fc = FakeClient()
    res = _search_numbers(fc, "repo:o/r is:open", T0)
    assert [x["number"] for x in res] == [1, 2]
    assert len(fc.queries) == 3


def test_pr_check_runs_filter_post_t0_close_hooks_and_censor_in_progress():
    from replay.collector import _fetch_pr_checks_at_t0
    from replay.github_client import ReadOnlyGitHubClient, ReadOnlyViolationError

    c = ReadOnlyGitHubClient(token="dummy")
    with pytest.raises(ReadOnlyViolationError):
        c.get_rest("POST repos/o/r/issues")
    with pytest.raises(ReadOnlyViolationError):
        c.graphql("mutation { addComment(input:{}) { clientMutationId } }")

    cache = {
        ("o/r", "sha1"): [
            # Pre-T0 completed check
            {"name": "pytest", "status": "completed", "conclusion": "success", "started_at": "2026-05-14T10:00:00Z", "completed_at": "2026-05-14T10:05:00Z"},
            # In-flight at T0 (started <= T0, completed > T0) -> must censor conclusion!
            {"name": "build", "status": "completed", "conclusion": "failure", "started_at": "2026-05-14T23:59:00Z", "completed_at": "2026-05-15T00:03:00Z"},
            # Post-T0 workflow (e.g., latest-changes triggered on PR close) -> excluded, NOT tainted!
            {"name": "latest-changes", "status": "completed", "conclusion": "skipped", "started_at": "2026-06-01T12:00:00Z", "completed_at": "2026-06-01T12:00:01Z"},
        ],
        ("o/r", "deleted_sha"): None,
    }
    checks, tainted = _fetch_pr_checks_at_t0(c, "o/r", "sha1", T0, is_live_post_t0=True, check_cache=cache)
    assert not tainted
    by_name = {x["name"]: x for x in checks}
    assert set(by_name.keys()) == {"pytest", "build"}
    assert by_name["pytest"]["conclusion"] == "success"
    assert by_name["build"]["status"] == "in_progress"
    assert by_name["build"]["conclusion"] is None

    _, tainted_404 = _fetch_pr_checks_at_t0(c, "o/r", "deleted_sha", T0, is_live_post_t0=True, check_cache=cache)
    assert tainted_404
