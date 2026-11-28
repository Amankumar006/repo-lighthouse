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


def test_graphql_firewall_blocks_bypasses_and_allows_string_literals():
    from replay.github_client import ReadOnlyGitHubClient, ReadOnlyViolationError

    c = ReadOnlyGitHubClient(token="dummy")
    called = []

    def fail_if_http(*args, **kwargs):
        called.append(args)
        raise AssertionError("_http_request must not be called for blocked GraphQL")

    c._http_request = fail_if_http

    blocked_queries = [
        "mutation { addComment(input:{}) { clientMutationId } }",
        "Mutation { addComment(input:{}) { clientMutationId } }",
        "# comment\n  mutation { addComment(input:{}) { clientMutationId } }",
        "\ufeffmutation { addComment(input:{}) { clientMutationId } }",
        ",mutation { addComment(input:{}) { clientMutationId } }",
        "query Q { viewer { login } } mutation M { addComment(input:{}) { clientMutationId } }",
        "query Q { viewer { login } }, mutation M { addComment(input:{}) { clientMutationId } }",
        "query Q { viewer { login } }\n  mutation M { addComment(input:{}) { clientMutationId } }",
        "{ viewer { login } } mutation { x }",
        "query Q($f: Filter = {a: 1}) { viewer { login } } mutation M { x }",
        "fragment F on Query { id } mutation M { x }",
        "subscription { viewer { login } }",
        "Subscription { viewer { login } }",
        "query Q { viewer { login } } subscription S { viewer { login } }",
        'query { search(query: "foo \\\\") { a } } mutation { x }',
        None,
        123,
        ["mutation { x }"],
    ]
    for bad in blocked_queries:
        with pytest.raises(ReadOnlyViolationError):
            c.graphql(bad)
    assert called == []

    def ok_http(url, method, data, label, allow_404):
        called.append((url, method))
        return {"body": '{"data": {"ok": true}}', "link": ""}

    c._http_request = ok_http
    safe_queries = [
        'query { search(query: "mutation subscription") { issueCount } }',
        'query { search(query: """\nmutation {\n  deleteIssue\n}\n""") { issueCount } }',
        'query { search(query: "say \\"mutation\\" please") { issueCount } }',
        'query { search(query: """keep \\""" mutation""") { issueCount } }',
        "{ viewer { login } }",
        'query ($mutation: String = "mutation") { viewer { login } }',
    ]
    for q in safe_queries:
        assert c.graphql(q) == {"ok": True}
    assert len(called) == len(safe_queries)


def test_rest_firewall_blocks_lowercase_verbs_and_external_hosts(monkeypatch):
    import urllib.request
    from replay.github_client import ReadOnlyGitHubClient, ReadOnlyViolationError

    c = ReadOnlyGitHubClient(token="secret-token")

    def fail_urlopen(*args, **kwargs):
        raise AssertionError("urlopen must not be called for blocked URLs or verbs")

    monkeypatch.setattr(urllib.request, "urlopen", fail_urlopen)

    for bad_ep in (
        "post repos/o/r/issues",
        "Patch /repos/o/r",
        "pUt repos/o/r",
        "delete repos/o/r",
        "POST\trepos/o/r",
        "GET POST repos/o/r",
        "https://evil.com/repos/o/r",
        "https://api.github.com.evil.com/repos/o/r",
        "https://api.github.com@evil.com/repos/o/r",
        "http://api.github.com/repos/o/r",
        "file:///etc/passwd",
        123,
    ):
        with pytest.raises(ReadOnlyViolationError):
            c.get_rest(bad_ep)

    with pytest.raises(ReadOnlyViolationError):
        c._http_request("https://evil.com/graphql", "POST", b"{}", "gql", False)
    with pytest.raises(ReadOnlyViolationError):
        c._http_request("https://api.github.com/repos/o/r/graphql", "POST", b"{}", "gql", False)

    # Pagination Link pointing to external host must be blocked before fetching page 2
    seen_urls = []

    class FakeResp:
        def __init__(self, body_str, link_str=""):
            self._body = body_str.encode("utf-8")
            self.headers = {"Link": link_str}

        def read(self):
            return self._body

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def fake_urlopen_ext_link(req, timeout=30):
        seen_urls.append(req.full_url)
        assert req.get_header("Authorization") == "Bearer secret-token"
        return FakeResp('[{"id": 1}]', '<https://evil.com/page2>; rel="next"')

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen_ext_link)
    with pytest.raises(ReadOnlyViolationError):
        c.get_rest("repos/o/r/issues", paginate=True)
    assert seen_urls == ["https://api.github.com/repos/o/r/issues"]

    # Valid same-host requests and pagination succeed
    pages_iter = iter([
        FakeResp('[{"id": 1}]', '<https://api.github.com/repos/o/r/issues?page=2>; rel="next"'),
        FakeResp('[{"id": 2}]', ""),
    ])
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout=30: next(pages_iter))
    assert c.get_rest("get repos/o/r/issues", paginate=True) == [{"id": 1}, {"id": 2}]


def test_pr_review_edits_and_dismissal_anti_leakage():
    from replay.collector import reconstruct_snapshot_at_t0

    # 1. Post-T0 review edit recovery using userContentEdits (both createdAt-only and editedAt)
    reviews_edited = [
        {
            "id": "PRR_1",
            "databaseId": 101,
            "url": "https://github.com/o/r/pull/7#pullrequestreview-101",
            "submittedAt": "2026-05-10T10:00:00Z",
            "state": "COMMENTED",
            "body": "Post-T0 edited review body",
            "authorAssociation": "MEMBER",
            "author": {"login": "maint1", "__typename": "User"},
            "userContentEdits": {
                "totalCount": 2,
                "nodes": [
                    {"createdAt": "2026-05-20T10:00:00Z", "diff": "Post-T0 edited review body", "deletedAt": None},
                    {"createdAt": "2026-05-10T10:00:00Z", "diff": "Original T0 review body", "deletedAt": None},
                ],
            },
        }
    ]
    _, rvs, tainted = filter_comments_and_reviews_at_t0([], reviews_edited, [], T0)
    assert not tainted
    assert len(rvs) == 1
    assert rvs[0]["body"] == "Original T0 review body"

    # 2. Deleted review edit or truncated review edits -> tainted
    reviews_deleted_edit = [
        {
            "databaseId": 102,
            "submittedAt": "2026-05-10T10:00:00Z",
            "state": "APPROVED",
            "body": "Redacted",
            "author": {"login": "maint1", "__typename": "User"},
            "userContentEdits": {
                "totalCount": 2,
                "nodes": [
                    {"createdAt": "2026-05-20T10:00:00Z", "diff": None, "deletedAt": "2026-05-21T00:00:00Z"},
                    {"createdAt": "2026-05-10T10:00:00Z", "diff": "Original", "deletedAt": None},
                ],
            },
        }
    ]
    _, _, tainted_del = filter_comments_and_reviews_at_t0([], reviews_deleted_edit, [], T0)
    assert tainted_del

    reviews_truncated = [
        {
            "databaseId": 103,
            "submittedAt": "2026-05-10T10:00:00Z",
            "state": "APPROVED",
            "body": "Current",
            "author": {"login": "maint1", "__typename": "User"},
            "userContentEdits": {"totalCount": 25, "nodes": []},
        }
    ]
    _, _, tainted_trunc = filter_comments_and_reviews_at_t0([], reviews_truncated, [], T0)
    assert tainted_trunc

    # 3. Post-T0 ReviewDismissedEvent restores non-dismissed state into recent_thread_at_t0
    reviews_dismissed = [
        {
            "id": "PRR_200",
            "databaseId": 200,
            "url": "https://github.com/o/r/pull/7#pullrequestreview-200",
            "submittedAt": "2026-05-12T10:00:00Z",
            "state": "DISMISSED",
            "body": "LGTM",
            "authorAssociation": "MEMBER",
            "author": {"login": "maint1", "__typename": "User"},
        }
    ]
    tl_post_dismiss = [
        {
            "__typename": "ReviewDismissedEvent",
            "createdAt": "2026-05-20T00:00:00Z",
            "previousReviewState": "APPROVED",
            "dismissalMessage": "Stale after push",
            "review": {"id": "PRR_200", "databaseId": 200, "url": "https://github.com/o/r/pull/7#pullrequestreview-200"},
        }
    ]
    muts = []
    _, rvs_restored, tainted_restored = filter_comments_and_reviews_at_t0([], reviews_dismissed, tl_post_dismiss, T0, mutations_out=muts)
    assert not tainted_restored
    assert rvs_restored[0]["state"] == "APPROVED"
    assert "inverted_post_t0_ReviewDismissedEvent" in muts

    # 4. DISMISSED without <= T0 dismissal event and without recoverable previousReviewState -> tainted
    _, _, tainted_no_ev = filter_comments_and_reviews_at_t0([], reviews_dismissed, [], T0)
    assert tainted_no_ev
    _, _, tainted_no_prev = filter_comments_and_reviews_at_t0(
        [],
        reviews_dismissed,
        [{"__typename": "ReviewDismissedEvent", "createdAt": "2026-05-20T00:00:00Z", "review": {"databaseId": 200}}],
        T0,
    )
    assert tainted_no_prev

    # 5. Pre-T0 dismissal stays DISMISSED cleanly
    tl_pre_dismiss = [
        {
            "__typename": "ReviewDismissedEvent",
            "createdAt": "2026-05-13T00:00:00Z",
            "previousReviewState": "CHANGES_REQUESTED",
            "review": {"databaseId": 200},
        }
    ]
    _, rvs_pre, tainted_pre = filter_comments_and_reviews_at_t0([], reviews_dismissed, tl_pre_dismiss, T0)
    assert not tainted_pre
    assert rvs_pre[0]["state"] == "DISMISSED"

    # 6. Post-T0 review submitted & dismissed > T0 does not taint pre-T0 PR
    reviews_with_post = [
        {"databaseId": 201, "submittedAt": "2026-05-12T10:00:00Z", "state": "APPROVED", "body": "ok", "author": {"login": "maint1"}},
        {"databaseId": 202, "submittedAt": "2026-05-18T10:00:00Z", "state": "DISMISSED", "body": "later", "author": {"login": "maint1"}},
    ]
    tl_post_only = [{"__typename": "ReviewDismissedEvent", "createdAt": "2026-05-20T00:00:00Z", "review": {"databaseId": 202}}]
    _, rvs_clean, tainted_post_only = filter_comments_and_reviews_at_t0([], reviews_with_post, tl_post_only, T0)
    assert not tainted_post_only
    assert len(rvs_clean) == 1 and rvs_clean[0]["id"] == 201

    # 7. End-to-end reconstruct_snapshot_at_t0 check: verifies GraphQL query fields,
    #    backward-compatibility on untouched pre-T0 PRs, and zero DISMISSED leak in digest
    class MockCollectorClient:
        def __init__(self):
            self.api_calls = 0
            self.graphql_queries = []

        def get_rest(self, ep, paginate=False):
            self.api_calls += 1
            if ep == "repos/o/r":
                return {"default_branch": "main", "license": {"spdx_id": "MIT"}}
            if ep.startswith("repos/o/r/commits?"):
                return [{"sha": "head0", "commit": {"committer": {"date": "2026-05-10T00:00:00Z"}, "message": "init"}}]
            if ep.startswith("repos/o/r/releases"):
                return []
            return None

        def graphql(self, q, variables=None):
            self.api_calls += 1
            self.graphql_queries.append(q)
            if "search(query:" in q:
                if "is:open" in (variables or {}).get("q", ""):
                    return {
                        "search": {
                            "issueCount": 2,
                            "pageInfo": {"hasNextPage": False},
                            "nodes": [
                                {"__typename": "PullRequest", "number": 10, "createdAt": "2026-05-01T00:00:00Z", "updatedAt": "2026-05-20T00:00:00Z"},
                                {"__typename": "PullRequest", "number": 11, "createdAt": "2026-05-01T00:00:00Z", "updatedAt": "2026-05-10T00:00:00Z"},
                            ],
                        }
                    }
                return {"search": {"issueCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []}}
            if "item_10:" in q:
                assert "REVIEW_DISMISSED_EVENT" in q
                assert "userContentEdits(last: 20)" in q
                return {
                    "repository": {
                        "item_10": {
                            "__typename": "PullRequest",
                            "number": 10,
                            "title": "PR 10",
                            "body": "Body",
                            "state": "OPEN",
                            "isDraft": False,
                            "createdAt": "2026-05-01T00:00:00Z",
                            "updatedAt": "2026-05-20T00:00:00Z",
                            "url": "https://github.com/o/r/pull/10",
                            "headRefOid": "sha10",
                            "author": {"login": "c1", "__typename": "User"},
                            "authorAssociation": "CONTRIBUTOR",
                            "labels": {"nodes": []},
                            "userContentEdits": {"pageInfo": {"hasNextPage": False}, "nodes": []},
                            "comments": {"pageInfo": {"hasNextPage": False}, "nodes": []},
                            "reviews": {
                                "pageInfo": {"hasNextPage": False},
                                "nodes": [
                                    {
                                        "id": "PRR_10",
                                        "databaseId": 1001,
                                        "url": "https://github.com/o/r/pull/10#pullrequestreview-1001",
                                        "submittedAt": "2026-05-10T00:00:00Z",
                                        "state": "DISMISSED",
                                        "body": "Edited after T0",
                                        "authorAssociation": "MEMBER",
                                        "author": {"login": "m1", "__typename": "User"},
                                        "userContentEdits": {
                                            "totalCount": 2,
                                            "nodes": [
                                                {"createdAt": "2026-05-20T00:00:00Z", "diff": "Edited after T0", "deletedAt": None},
                                                {"createdAt": "2026-05-10T00:00:00Z", "diff": "Clean T0 review", "deletedAt": None},
                                            ],
                                        },
                                    }
                                ],
                            },
                            "commits": {"nodes": [{"commit": {"oid": "sha10", "committedDate": "2026-05-01T00:00:00Z", "pushedDate": "2026-05-01T00:00:00Z"}}]},
                            "timelineItems": {
                                "pageInfo": {"hasNextPage": False},
                                "nodes": [
                                    {
                                        "__typename": "ReviewDismissedEvent",
                                        "createdAt": "2026-05-20T00:00:00Z",
                                        "previousReviewState": "CHANGES_REQUESTED",
                                        "review": {"id": "PRR_10", "databaseId": 1001},
                                    }
                                ],
                            },
                        }
                    }
                }
            if "item_11:" in q:
                # Backward-compatible legacy/untouched PR lacking userContentEdits & timelineItems
                return {
                    "repository": {
                        "item_11": {
                            "__typename": "PullRequest",
                            "number": 11,
                            "title": "PR 11",
                            "body": "Untouched",
                            "state": "OPEN",
                            "isDraft": False,
                            "createdAt": "2026-05-01T00:00:00Z",
                            "updatedAt": "2026-05-10T00:00:00Z",
                            "url": "https://github.com/o/r/pull/11",
                            "headRefOid": "sha11",
                            "author": {"login": "c2", "__typename": "User"},
                            "authorAssociation": "CONTRIBUTOR",
                            "labels": {"nodes": []},
                            "comments": {"pageInfo": {"hasNextPage": False}, "nodes": []},
                            "reviews": {
                                "pageInfo": {"hasNextPage": False},
                                "nodes": [
                                    {
                                        "databaseId": 1101,
                                        "submittedAt": "2026-05-05T00:00:00Z",
                                        "state": "DISMISSED",
                                        "body": "Pre-T0 dismissed",
                                        "authorAssociation": "MEMBER",
                                        "author": {"login": "m1", "__typename": "User"},
                                    }
                                ],
                            },
                        }
                    }
                }
            return {}

    snap = reconstruct_snapshot_at_t0(MockCollectorClient(), "o/r", "2026-05-15T00:00:00Z", fetch_checks=False)
    assert snap["snapshot_metadata"]["reconstruction_manifest"]["tainted_excluded_count"] == 0
    digest_by_num = {d["number"]: d for d in snap["shared_input_digest"]}
    assert digest_by_num[10]["recent_thread_at_t0"][0]["kind"] == "review:CHANGES_REQUESTED"
    assert digest_by_num[10]["recent_thread_at_t0"][0]["body"] == "Clean T0 review"
    assert digest_by_num[11]["recent_thread_at_t0"][0]["kind"] == "review:DISMISSED"
