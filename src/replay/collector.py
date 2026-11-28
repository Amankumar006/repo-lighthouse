"""
Orchestrates point-in-time historical snapshot reconstruction and outcome extraction
from GitHub GraphQL and REST APIs.
"""

from concurrent.futures import ThreadPoolExecutor
import datetime
import hashlib
import json
import threading
from typing import Any, Dict, List, Optional, Tuple

from replay.github_client import ReadOnlyGitHubClient
from replay.models import (
    PROVENANCE_EXACT,
    PROVENANCE_RECONSTRUCTED,
    PROVENANCE_TAINTED,
)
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


def _search_numbers(client: ReadOnlyGitHubClient, query_str: str, t0: datetime.datetime) -> List[Dict[str, Any]]:
    """Paginate GraphQL search returning lightweight item headers."""
    gql = """
    query($q: String!, $cursor: String) {
      search(query: $q, type: ISSUE, first: 100, after: $cursor) {
        issueCount
        pageInfo { hasNextPage endCursor }
        nodes {
          __typename
          ... on Issue { number createdAt updatedAt closedAt }
          ... on PullRequest { number createdAt updatedAt closedAt mergedAt }
        }
      }
    }
    """
    results: List[Dict[str, Any]] = []
    cursor: Optional[str] = None
    while True:
        data = client.graphql(gql, {"q": query_str, "cursor": cursor})
        search_res = data.get("search") or {}
        if cursor is None and int(search_res.get("issueCount") or 0) > 950:
            if " is:issue" not in query_str and " is:pr" not in query_str:
                return (
                    _search_numbers(client, query_str + " is:issue", t0)
                    + _search_numbers(client, query_str + " is:pr", t0)
                )
            raise RuntimeError(
                f"GitHub search exceeded 950 results ({search_res.get('issueCount')}) for query: {query_str}"
            )
        for node in search_res.get("nodes") or []:
            if node and node.get("number") and node.get("createdAt"):
                if parse_ts(node["createdAt"]) <= t0:
                    results.append(node)
        pi = search_res.get("pageInfo") or {}
        if not pi.get("hasNextPage"):
            break
        cursor = pi.get("endCursor")
    return results


def discover_candidate_numbers(
    client: ReadOnlyGitHubClient,
    repo: str,
    t0: datetime.datetime,
) -> Dict[int, Dict[str, Any]]:
    """
    Discover all issues and PRs that could possibly be open at T0:
    created_at <= T0 AND (currently open OR closed >= T0 - 1d).
    """
    t0_plus = (t0 + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    t0_minus = (t0 - datetime.timedelta(days=1)).strftime("%Y-%m-%d")

    by_num: Dict[int, Dict[str, Any]] = {}
    for qualifier in (
        f"repo:{repo} is:open created:<={t0_plus}",
        f"repo:{repo} is:closed closed:>={t0_minus} created:<={t0_plus}",
    ):
        # Split issue vs PR if needed; run directly first
        nodes = _search_numbers(client, qualifier, t0)
        for n in nodes:
            by_num[int(n["number"])] = n
    return by_num


def _fetch_item_batch(
    client: ReadOnlyGitHubClient,
    repo: str,
    numbers: List[int],
    include_full_history: bool,
) -> Dict[int, Dict[str, Any]]:
    """Fetch batched item details via GraphQL aliases in chunks of 15."""
    owner, name = repo.split("/")
    items_out: Dict[int, Dict[str, Any]] = {}
    chunk_size = 12 if include_full_history else 20

    for i in range(0, len(numbers), chunk_size):
        chunk = numbers[i : i + chunk_size]
        aliases = []
        for num in chunk:
            if include_full_history:
                aliases.append(f"""
                item_{num}: issueOrPullRequest(number: {num}) {{
                  __typename
                  ... on Issue {{
                    number title body state createdAt updatedAt closedAt url
                    author {{ login __typename }} authorAssociation
                    labels(first: 25) {{ nodes {{ name }} }}
                    userContentEdits(first: 20) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ createdAt editedAt deletedAt diff }} }}
                    comments(first: 100) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ id databaseId createdAt body authorAssociation author {{ login __typename }} userContentEdits(first: 10) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ createdAt editedAt deletedAt diff }} }} }}
                    }}
                    timelineItems(first: 100, itemTypes: [CLOSED_EVENT, REOPENED_EVENT, RENAMED_TITLE_EVENT, LABELED_EVENT, UNLABELED_EVENT, MARKED_AS_DUPLICATE_EVENT, COMMENT_DELETED_EVENT]) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{
                        __typename
                        ... on ClosedEvent {{ createdAt stateReason actor {{ login __typename }} }}
                        ... on ReopenedEvent {{ createdAt actor {{ login __typename }} }}
                        ... on RenamedTitleEvent {{ createdAt previousTitle currentTitle }}
                        ... on LabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                        ... on UnlabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                        ... on MarkedAsDuplicateEvent {{ createdAt actor {{ login __typename }} }}
                        ... on CommentDeletedEvent {{ createdAt }}
                      }}
                    }}
                  }}
                  ... on PullRequest {{
                    number title body state isDraft createdAt updatedAt closedAt mergedAt url
                    headRefOid
                    author {{ login __typename }} authorAssociation
                    mergedBy {{ login __typename }}
                    labels(first: 25) {{ nodes {{ name }} }}
                    userContentEdits(first: 20) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ createdAt editedAt deletedAt diff }} }}
                    comments(first: 100) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ id databaseId createdAt body authorAssociation author {{ login __typename }} userContentEdits(first: 10) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ createdAt editedAt deletedAt diff }} }} }}
                    }}
                    reviews(first: 50) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ id databaseId url submittedAt state body authorAssociation author {{ login __typename }} userContentEdits(last: 20) {{ totalCount pageInfo {{ hasNextPage hasPreviousPage endCursor }} nodes {{ createdAt editedAt deletedAt diff }} }} }}
                    }}
                    commits(last: 50) {{
                      nodes {{ commit {{ oid committedDate pushedDate }} }}
                    }}
                    timelineItems(first: 100, itemTypes: [CLOSED_EVENT, REOPENED_EVENT, MERGED_EVENT, RENAMED_TITLE_EVENT, LABELED_EVENT, UNLABELED_EVENT, CONVERT_TO_DRAFT_EVENT, READY_FOR_REVIEW_EVENT, HEAD_REF_FORCE_PUSHED_EVENT, COMMENT_DELETED_EVENT, REVIEW_DISMISSED_EVENT]) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{
                        __typename
                        ... on ClosedEvent {{ createdAt stateReason actor {{ login __typename }} }}
                        ... on ReopenedEvent {{ createdAt actor {{ login __typename }} }}
                        ... on MergedEvent {{ createdAt actor {{ login __typename }} }}
                        ... on RenamedTitleEvent {{ createdAt previousTitle currentTitle }}
                        ... on LabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                        ... on UnlabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                        ... on ConvertToDraftEvent {{ createdAt }}
                        ... on ReadyForReviewEvent {{ createdAt }}
                        ... on HeadRefForcePushedEvent {{ createdAt beforeCommit {{ oid }} }}
                        ... on CommentDeletedEvent {{ createdAt }}
                        ... on ReviewDismissedEvent {{ createdAt previousReviewState dismissalMessage review {{ id databaseId url }} actor {{ login __typename }} }}
                      }}
                    }}
                  }}
                }}
                """)
            else:
                aliases.append(f"""
                item_{num}: issueOrPullRequest(number: {num}) {{
                  __typename
                  ... on Issue {{
                    number title body state createdAt updatedAt closedAt url
                    author {{ login __typename }} authorAssociation
                    labels(first: 25) {{ nodes {{ name }} }}
                    comments(first: 100) {{
                      pageInfo {{ hasNextPage endCursor }}
                      totalCount
                      nodes {{ databaseId createdAt body authorAssociation author {{ login __typename }} }}
                    }}
                  }}
                  ... on PullRequest {{
                    number title body state isDraft createdAt updatedAt closedAt mergedAt url
                    headRefOid
                    author {{ login __typename }} authorAssociation
                    labels(first: 25) {{ nodes {{ name }} }}
                    comments(first: 100) {{
                      pageInfo {{ hasNextPage endCursor }}
                      totalCount
                      nodes {{ databaseId createdAt body authorAssociation author {{ login __typename }} }}
                    }}
                    reviews(first: 50) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ databaseId submittedAt state body authorAssociation author {{ login __typename }} }}
                    }}
                  }}
                }}
                """)

        gql = f"query($owner: String!, $name: String!) {{ repository(owner: $owner, name: $name) {{ {''.join(aliases)} }} }}"
        data = client.graphql(gql, {"owner": owner, "name": name})
        repo_data = data.get("repository") or {}
        for num in chunk:
            node = repo_data.get(f"item_{num}")
            if node:
                items_out[num] = node

    return items_out


def _paginate_extra_timeline_if_needed(client: ReadOnlyGitHubClient, repo: str, number: int, node: Dict[str, Any]) -> None:
    """If timelineItems exceeded 100 items, paginate remaining items cleanly."""
    tl = node.get("timelineItems") or {}
    pi = tl.get("pageInfo") or {}
    if not pi.get("hasNextPage"):
        return
    owner, name = repo.split("/")
    cursor = pi.get("endCursor")
    is_pr = node.get("__typename") == "PullRequest"
    types_str = (
        "[CLOSED_EVENT, REOPENED_EVENT, MERGED_EVENT, RENAMED_TITLE_EVENT, LABELED_EVENT, UNLABELED_EVENT, CONVERT_TO_DRAFT_EVENT, READY_FOR_REVIEW_EVENT, HEAD_REF_FORCE_PUSHED_EVENT, COMMENT_DELETED_EVENT, REVIEW_DISMISSED_EVENT]"
        if is_pr
        else "[CLOSED_EVENT, REOPENED_EVENT, RENAMED_TITLE_EVENT, LABELED_EVENT, UNLABELED_EVENT, MARKED_AS_DUPLICATE_EVENT, COMMENT_DELETED_EVENT]"
    )
    while cursor:
        q = f"""
        query($owner: String!, $name: String!, $num: Int!, $cursor: String) {{
          repository(owner: $owner, name: $name) {{
            issueOrPullRequest(number: $num) {{
              ... on {'PullRequest' if is_pr else 'Issue'} {{
                timelineItems(first: 100, after: $cursor, itemTypes: {types_str}) {{
                  pageInfo {{ hasNextPage endCursor }}
                  nodes {{
                    __typename
                    ... on ClosedEvent {{ createdAt stateReason actor {{ login __typename }} }}
                    ... on ReopenedEvent {{ createdAt actor {{ login __typename }} }}
                    ... on RenamedTitleEvent {{ createdAt previousTitle currentTitle }}
                    ... on LabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                    ... on UnlabeledEvent {{ createdAt label {{ name }} actor {{ login __typename }} }}
                    ... on CommentDeletedEvent {{ createdAt }}
                    {'... on MergedEvent { createdAt actor { login __typename } } ... on ConvertToDraftEvent { createdAt } ... on ReadyForReviewEvent { createdAt } ... on HeadRefForcePushedEvent { createdAt beforeCommit { oid } } ... on ReviewDismissedEvent { createdAt previousReviewState dismissalMessage review { id databaseId url } actor { login __typename } }' if is_pr else '... on MarkedAsDuplicateEvent { createdAt actor { login __typename } }'}
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        res = client.graphql(q, {"owner": owner, "name": name, "num": number, "cursor": cursor})
        extra = ((res.get("repository") or {}).get("issueOrPullRequest") or {}).get("timelineItems") or {}
        tl["nodes"].extend(extra.get("nodes") or [])
        epi = extra.get("pageInfo") or {}
        if not epi.get("hasNextPage"):
            break
        cursor = epi.get("endCursor")


def _paginate_extra_comments_and_reviews(
    client: ReadOnlyGitHubClient, repo: str, number: int, node: Dict[str, Any], include_edits: bool
) -> None:
    """Paginate remaining comments and PR reviews if initial GraphQL page was truncated."""
    owner, name = repo.split("/")
    type_name = "PullRequest" if node.get("__typename") == "PullRequest" else "Issue"

    cm_conn = node.get("comments") or {}
    cm_pi = cm_conn.get("pageInfo") or {}
    cursor = cm_pi.get("endCursor") if cm_pi.get("hasNextPage") else None
    edits_frag = "id userContentEdits(first: 10) { pageInfo { hasNextPage endCursor } nodes { createdAt editedAt deletedAt diff } }" if include_edits else ""
    while cursor:
        q = f"""
        query($owner: String!, $name: String!, $num: Int!, $cursor: String) {{
          repository(owner: $owner, name: $name) {{
            issueOrPullRequest(number: $num) {{
              ... on {type_name} {{
                comments(first: 100, after: $cursor) {{
                  pageInfo {{ hasNextPage endCursor }}
                  nodes {{ databaseId createdAt body authorAssociation author {{ login __typename }} {edits_frag} }}
                }}
              }}
            }}
          }}
        }}
        """
        res = client.graphql(q, {"owner": owner, "name": name, "num": number, "cursor": cursor})
        extra = ((res.get("repository") or {}).get("issueOrPullRequest") or {}).get("comments") or {}
        cm_conn.setdefault("nodes", []).extend(extra.get("nodes") or [])
        epi = extra.get("pageInfo") or {}
        cursor = epi.get("endCursor") if epi.get("hasNextPage") else None

    if include_edits:
        uce = node.get("userContentEdits") or {}
        uce_pi = uce.get("pageInfo") or {}
        uce_cur = uce_pi.get("endCursor") if uce_pi.get("hasNextPage") else None
        while uce_cur:
            q = f"""
            query($owner: String!, $name: String!, $num: Int!, $cursor: String) {{
              repository(owner: $owner, name: $name) {{
                issueOrPullRequest(number: $num) {{
                  ... on {type_name} {{
                    userContentEdits(first: 50, after: $cursor) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ createdAt editedAt deletedAt diff }}
                    }}
                  }}
                }}
              }}
            }}
            """
            res = client.graphql(q, {"owner": owner, "name": name, "num": number, "cursor": uce_cur})
            extra_u = ((res.get("repository") or {}).get("issueOrPullRequest") or {}).get("userContentEdits") or {}
            uce.setdefault("nodes", []).extend(extra_u.get("nodes") or [])
            upi = extra_u.get("pageInfo") or {}
            uce_pi["hasNextPage"] = bool(upi.get("hasNextPage"))
            uce_cur = upi.get("endCursor") if upi.get("hasNextPage") else None

        for cm in cm_conn.get("nodes") or []:
            cm_uce = cm.get("userContentEdits") or {}
            cm_pi2 = cm_uce.get("pageInfo") or {}
            cm_id = cm.get("id")
            cm_cur = cm_pi2.get("endCursor") if (cm_pi2.get("hasNextPage") and cm_id) else None
            while cm_cur:
                q = """
                query($id: ID!, $cursor: String) {
                  node(id: $id) {
                    ... on IssueComment {
                      userContentEdits(first: 50, after: $cursor) {
                        pageInfo { hasNextPage endCursor }
                        nodes { createdAt editedAt deletedAt diff }
                      }
                    }
                  }
                }
                """
                res = client.graphql(q, {"id": cm_id, "cursor": cm_cur})
                extra_cu = (res.get("node") or {}).get("userContentEdits") or {}
                cm_uce.setdefault("nodes", []).extend(extra_cu.get("nodes") or [])
                cupi = extra_cu.get("pageInfo") or {}
                cm_pi2["hasNextPage"] = bool(cupi.get("hasNextPage"))
                cm_cur = cupi.get("endCursor") if cupi.get("hasNextPage") else None

    if type_name == "PullRequest":
        rv_conn = node.get("reviews") or {}
        rv_pi = rv_conn.get("pageInfo") or {}
        rv_cursor = rv_pi.get("endCursor") if rv_pi.get("hasNextPage") else None
        rv_edits_frag = (
            "id url userContentEdits(last: 20) { totalCount pageInfo { hasNextPage hasPreviousPage endCursor } nodes { createdAt editedAt deletedAt diff } }"
            if include_edits
            else ""
        )
        while rv_cursor:
            q = f"""
            query($owner: String!, $name: String!, $num: Int!, $cursor: String) {{
              repository(owner: $owner, name: $name) {{
                issueOrPullRequest(number: $num) {{
                  ... on PullRequest {{
                    reviews(first: 50, after: $cursor) {{
                      pageInfo {{ hasNextPage endCursor }}
                      nodes {{ databaseId submittedAt state body authorAssociation author {{ login __typename }} {rv_edits_frag} }}
                    }}
                  }}
                }}
              }}
            }}
            """
            res = client.graphql(q, {"owner": owner, "name": name, "num": number, "cursor": rv_cursor})
            extra = ((res.get("repository") or {}).get("issueOrPullRequest") or {}).get("reviews") or {}
            rv_conn.setdefault("nodes", []).extend(extra.get("nodes") or [])
            epi = extra.get("pageInfo") or {}
            rv_cursor = epi.get("endCursor") if epi.get("hasNextPage") else None


def get_repo_context_at_t0(client: ReadOnlyGitHubClient, repo: str, t0: datetime.datetime) -> Dict[str, Any]:
    """Fetch default branch HEAD commit <= T0 and latest non-draft release <= T0."""
    repo_info = client.get_rest(f"repos/{repo}")
    default_branch = repo_info["default_branch"]
    t0_iso = t0.strftime("%Y-%m-%dT%H:%M:%SZ")

    commits = client.get_rest(f"repos/{repo}/commits?sha={default_branch}&until={t0_iso}&per_page=5") or []
    head_commit = None
    if commits and isinstance(commits, list):
        c0 = commits[0]
        head_commit = {
            "sha": c0["sha"],
            "date": c0["commit"]["committer"]["date"],
            "message": c0["commit"]["message"].split("\n")[0],
        }

    releases = client.get_rest(f"repos/{repo}/releases?per_page=30") or []
    latest_release = None
    if isinstance(releases, list):
        valid_rels = [
            rel for rel in releases
            if not rel.get("draft") and rel.get("published_at") and parse_ts(rel["published_at"]) <= t0
        ]
        if valid_rels:
            valid_rels.sort(key=lambda r: parse_ts(r["published_at"]), reverse=True)
            top = valid_rels[0]
            latest_release = {
                "tag_name": top.get("tag_name"),
                "published_at": top.get("published_at"),
                "name": top.get("name"),
            }

    return {
        "repo": repo,
        "license": (repo_info.get("license") or {}).get("spdx_id"),
        "default_branch": default_branch,
        "head_commit_at_t0": head_commit,
        "latest_release_at_t0": latest_release,
    }


def _fetch_raw_check_runs_cached(
    client: ReadOnlyGitHubClient,
    repo: str,
    head_sha: str,
    check_cache: Optional[Dict[Tuple[str, str], Optional[List[Dict[str, Any]]]]] = None,
    cache_lock: Optional[threading.Lock] = None,
) -> Optional[List[Dict[str, Any]]]:
    """Fetch full raw check-runs list for `(repo, head_sha)`, using cache & pagination."""
    cache_key = (repo, head_sha)
    if check_cache is not None:
        if cache_lock:
            with cache_lock:
                if cache_key in check_cache:
                    return check_cache[cache_key]
        elif cache_key in check_cache:
            return check_cache[cache_key]

    all_runs: List[Dict[str, Any]] = []
    page = 1
    while True:
        res = client.get_rest(f"repos/{repo}/commits/{head_sha}/check-runs?per_page=100&page={page}")
        if res is None:
            raw_val: Optional[List[Dict[str, Any]]] = None
            break
        batch = res.get("check_runs") or []
        all_runs.extend(batch)
        total = int(res.get("total_count") or len(all_runs))
        if len(all_runs) >= total or not batch:
            raw_val = all_runs
            break
        page += 1

    if check_cache is not None:
        if cache_lock:
            with cache_lock:
                check_cache[cache_key] = raw_val
        else:
            check_cache[cache_key] = raw_val
    return raw_val


def _fetch_pr_checks_at_t0(
    client: ReadOnlyGitHubClient,
    repo: str,
    head_sha: str,
    t0: datetime.datetime,
    is_live_post_t0: bool,
    check_cache: Optional[Dict[Tuple[str, str], Optional[List[Dict[str, Any]]]]] = None,
    cache_lock: Optional[threading.Lock] = None,
) -> Tuple[List[Dict[str, Any]], bool]:
    """
    Fetch check runs for `head_sha` active at <= T0. Returns (check_runs, is_tainted).
    Filters strictly to `started_at <= T0` (ignoring post-T0 close/merge workflows such as
    `latest-changes` or `labeler` appended after T0) and censors conclusions of runs that
    completed after T0. Marks `is_tainted=True` only on 404/deleted commit SHAs.
    """
    runs = _fetch_raw_check_runs_cached(client, repo, head_sha, check_cache=check_cache, cache_lock=cache_lock)
    if runs is None:
        return [], True

    by_name: Dict[str, Dict[str, Any]] = {}
    unnamed: List[Dict[str, Any]] = []
    for cr in runs:
        started = cr.get("started_at")
        completed = cr.get("completed_at")
        ref_ts = started or completed
        if ref_ts and parse_ts(ref_ts) > t0:
            # Post-T0 check run (e.g. PR close/label workflow or re-run appended later)
            continue

        in_progress_at_t0 = completed is not None and parse_ts(completed) > t0
        entry = {
            "name": cr.get("name"),
            "status": "in_progress" if in_progress_at_t0 else cr.get("status"),
            "conclusion": None if in_progress_at_t0 else cr.get("conclusion"),
            "started_at": started,
            "completed_at": None if in_progress_at_t0 else completed,
        }
        cname = cr.get("name")
        if cname:
            prev = by_name.get(cname)
            if prev is None or (started and (not prev.get("started_at") or parse_ts(started) >= parse_ts(prev["started_at"]))):
                by_name[cname] = entry
        else:
            unnamed.append(entry)

    simplified = list(by_name.values()) + unnamed
    return simplified, False


def reconstruct_snapshot_at_t0(
    client: ReadOnlyGitHubClient,
    repo: str,
    t0_iso: str,
    fetch_checks: bool = True,
    include_outcomes: bool = False,
    outcome_window_days: int = 30,
    apply_digest: bool = True,
    check_cache: Optional[Dict[Tuple[str, str], Optional[List[Dict[str, Any]]]]] = None,
) -> Dict[str, Any]:
    """
    Reconstruct full point-in-time snapshot at T0 (and optional outcome window).
    """
    t0 = parse_ts(t0_iso)
    repo_ctx = get_repo_context_at_t0(client, repo, t0)
    candidates = discover_candidate_numbers(client, repo, t0)

    untouched_nums = [num for num, hdr in candidates.items() if parse_ts(hdr["updatedAt"]) <= t0]
    modified_nums = [num for num, hdr in candidates.items() if parse_ts(hdr["updatedAt"]) > t0]

    details: Dict[int, Dict[str, Any]] = {}
    if untouched_nums:
        untouched_details = _fetch_item_batch(client, repo, sorted(untouched_nums), include_full_history=False)
        for num, node in untouched_details.items():
            _paginate_extra_comments_and_reviews(client, repo, num, node, include_edits=False)
        details.update(untouched_details)
    if modified_nums:
        mod_details = _fetch_item_batch(client, repo, sorted(modified_nums), include_full_history=True)
        for num, node in mod_details.items():
            _paginate_extra_timeline_if_needed(client, repo, num, node)
            _paginate_extra_comments_and_reviews(client, repo, num, node, include_edits=True)
        details.update(mod_details)

    if check_cache is None:
        check_cache = {}
    cache_lock = threading.Lock()

    if fetch_checks:
        shas_to_warm: List[str] = []
        seen_shas = set()
        for num in sorted(details.keys()):
            node = details[num]
            if node.get("__typename") != "PullRequest":
                continue
            was_mod = num in modified_nums
            if was_mod:
                tl_nodes = (node.get("timelineItems") or {}).get("nodes", [])
                st, _ = replay_lifecycle_state_at_t0(node["createdAt"], tl_nodes, t0)
                if st != "open":
                    continue
                commit_nodes = [c["commit"] for c in (node.get("commits") or {}).get("nodes", []) if c and c.get("commit")]
                sha_t0, _, sha_tainted = resolve_pr_head_sha_at_t0(node.get("headRefOid", ""), commit_nodes, tl_nodes, t0)
                if sha_tainted or not sha_t0:
                    continue
            else:
                if node.get("state") != "OPEN":
                    continue
                sha_t0 = node.get("headRefOid")
            if sha_t0 and (repo, sha_t0) not in check_cache and sha_t0 not in seen_shas:
                seen_shas.add(sha_t0)
                shas_to_warm.append(sha_t0)
        if shas_to_warm:
            with ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(
                    lambda sha: _fetch_raw_check_runs_cached(client, repo, sha, check_cache=check_cache, cache_lock=cache_lock),
                    shas_to_warm,
                ))

    clean_open_items: List[Dict[str, Any]] = []
    tainted_items: List[Dict[str, Any]] = []
    closed_before_t0_count = 0
    exact_count = 0
    reconstructed_count = 0
    items_for_outcomes: List[Dict[str, Any]] = []

    for num in sorted(details.keys()):
        node = details[num]
        is_pr = node.get("__typename") == "PullRequest"
        was_modified_post_t0 = num in modified_nums
        tl_nodes = (node.get("timelineItems") or {}).get("nodes", []) if was_modified_post_t0 else []
        mutations_inverted: List[str] = []
        tainted_reasons: List[str] = []

        # 1. Lifecycle state at T0
        if was_modified_post_t0:
            state_t0, life_muts = replay_lifecycle_state_at_t0(node["createdAt"], tl_nodes, t0)
            mutations_inverted.extend(life_muts)
        else:
            state_t0 = "open" if node.get("state") == "OPEN" else "closed"

        if state_t0 != "open":
            closed_before_t0_count += 1
            continue

        # 2. Title & Body
        if was_modified_post_t0:
            title_t0, ren_muts, ren_broken = invert_title_renames_at_t0(node["title"], tl_nodes, t0)
            mutations_inverted.extend(ren_muts)
            if ren_broken:
                tainted_reasons.append("broken_renamed_event_chain")

            uce = node.get("userContentEdits") or {}
            body_t0, body_muts, body_tainted = recover_body_at_t0(
                node.get("body") or "",
                node["createdAt"],
                uce.get("nodes") or [],
                bool((uce.get("pageInfo") or {}).get("hasNextPage")),
                t0,
            )
            mutations_inverted.extend(body_muts)
            if body_tainted:
                tainted_reasons.append("unrecoverable_or_deleted_body_edit")
        else:
            title_t0 = node["title"]
            body_t0 = node.get("body") or ""

        # 3. Labels
        cur_labels = [l["name"] for l in (node.get("labels") or {}).get("nodes", []) if l]
        if was_modified_post_t0:
            labels_t0, lbl_muts, lbl_tainted = replay_labels_at_t0(cur_labels, tl_nodes, t0)
            mutations_inverted.extend(lbl_muts)
            if lbl_tainted:
                tainted_reasons.append("label_replay_error")
        else:
            labels_t0 = sorted(set(cur_labels))

        # 4. Draft status
        is_draft_t0 = bool(node.get("isDraft", False))
        if is_pr and was_modified_post_t0:
            is_draft_t0, draft_muts = invert_draft_state_at_t0(is_draft_t0, tl_nodes, t0)
            mutations_inverted.extend(draft_muts)

        # 5. Comments & Reviews <= T0
        raw_comments = (node.get("comments") or {}).get("nodes", [])
        raw_reviews = (node.get("reviews") or {}).get("nodes", []) if is_pr else []
        comments_t0, reviews_t0, thread_tainted = filter_comments_and_reviews_at_t0(
            raw_comments,
            raw_reviews,
            tl_nodes,
            t0,
            trusted_pre_t0_only=not was_modified_post_t0,
            mutations_out=mutations_inverted,
        )
        if thread_tainted:
            tainted_reasons.append("deleted_or_unrecoverable_comment")

        # 6. PR head SHA & Check Runs <= T0
        head_sha_t0 = node.get("headRefOid") if is_pr else None
        pr_checks_t0: Optional[List[Dict[str, Any]]] = None
        if is_pr:
            if was_modified_post_t0:
                commit_nodes = [c["commit"] for c in (node.get("commits") or {}).get("nodes", []) if c and c.get("commit")]
                head_sha_t0, sha_muts, sha_tainted = resolve_pr_head_sha_at_t0(
                    node.get("headRefOid", ""),
                    commit_nodes,
                    tl_nodes,
                    t0,
                )
                mutations_inverted.extend(sha_muts)
                if sha_tainted or not head_sha_t0:
                    tainted_reasons.append("unresolvable_pr_head_sha")
            if fetch_checks and head_sha_t0 and not tainted_reasons:
                pr_checks_t0, checks_tainted = _fetch_pr_checks_at_t0(
                    client,
                    repo,
                    head_sha_t0,
                    t0,
                    is_live_post_t0=was_modified_post_t0,
                    check_cache=check_cache,
                    cache_lock=cache_lock,
                )
                if checks_tainted:
                    tainted_reasons.append("post_t0_check_rerun_overwrite_or_404")

        # Compute updated_at_at_t0 strictly from <= T0 activity
        ts_candidates = [node["createdAt"]]
        ts_candidates.extend(c["created_at"] for c in comments_t0)
        ts_candidates.extend(r["submitted_at"] for r in reviews_t0)
        if was_modified_post_t0:
            for ev in tl_nodes:
                if ev.get("createdAt") and parse_ts(ev["createdAt"]) <= t0:
                    ts_candidates.append(ev["createdAt"])
        else:
            ts_candidates.append(node["updatedAt"])
        updated_at_t0 = max(ts_candidates, key=parse_ts)

        if tainted_reasons:
            status = PROVENANCE_TAINTED
        elif mutations_inverted:
            status = PROVENANCE_RECONSTRUCTED
            reconstructed_count += 1
        else:
            status = PROVENANCE_EXACT
            exact_count += 1

        item_record = {
            "number": num,
            "type": "pull_request" if is_pr else "issue",
            "state_at_t0": "open",
            "is_draft_at_t0": is_draft_t0,
            "title_at_t0": title_t0,
            "body_at_t0": body_t0,
            "author": (node.get("author") or {}).get("login"),
            "author_association": node.get("authorAssociation"),
            "created_at": node["createdAt"],
            "updated_at_at_t0": updated_at_t0,
            "labels_at_t0": labels_t0,
            "comment_count_at_t0": len(comments_t0),
            "comments_at_t0": comments_t0,
            "reviews_at_t0": reviews_t0 if is_pr else None,
            "head_sha_at_t0": head_sha_t0,
            "pr_checks_at_t0": pr_checks_t0,
            "url": node.get("url"),
            "reconstruction_audit": {
                "status": status,
                "mutations_inverted": mutations_inverted,
                "tainted_reasons": tainted_reasons,
            },
        }

        if status == PROVENANCE_TAINTED:
            tainted_items.append(item_record)
        else:
            clean_open_items.append(item_record)

        if include_outcomes:
            items_for_outcomes.append({
                "number": num,
                "author": (node.get("author") or {}).get("login"),
                "merged_at": node.get("mergedAt"),
                "merged_by": node.get("mergedBy"),
                "all_comments": [
                    {
                        "created_at": cm.get("createdAt"),
                        "body": cm.get("body"),
                        "author_association": cm.get("authorAssociation"),
                        "author_obj": cm.get("author"),
                    }
                    for cm in raw_comments
                ],
                "all_reviews": [
                    {
                        "submitted_at": rv.get("submittedAt"),
                        "state": rv.get("state"),
                        "body": rv.get("body"),
                        "author_association": rv.get("authorAssociation"),
                        "author_obj": rv.get("author"),
                    }
                    for rv in raw_reviews
                ],
                "timeline_events": tl_nodes,
                "is_tainted": (status == PROVENANCE_TAINTED),
            })

    outcomes = None
    if include_outcomes:
        clean_outcome_inputs = [x for x in items_for_outcomes if not x["is_tainted"]]
        all_outcomes = extract_outcomes_in_window(clean_outcome_inputs, t0, window_days=outcome_window_days)
        tainted_outcome_inputs = [x for x in items_for_outcomes if x["is_tainted"]]
        tainted_outcomes = extract_outcomes_in_window(tainted_outcome_inputs, t0, window_days=outcome_window_days)
        all_outcomes["tainted_excluded_tier_a_numbers"] = tainted_outcomes["tier_a_acted_numbers"]
        all_outcomes["tainted_excluded_count"] = len(tainted_outcomes["tier_a_acted_numbers"])
        outcomes = all_outcomes

    payload: Dict[str, Any] = {
        "snapshot_metadata": {
            "t0": t0_iso,
            "repo": repo,
            "api_calls_made": client.api_calls,
            "reconstruction_manifest": {
                "candidates_discovered": len(details),
                "closed_before_t0_filtered": closed_before_t0_count,
                "open_at_t0_total": len(clean_open_items) + len(tainted_items),
                "exact_count": exact_count,
                "reconstructed_count": reconstructed_count,
                "tainted_excluded_count": len(tainted_items),
            },
        },
        "repo_context": repo_ctx,
        "clean_open_items": clean_open_items,
        "tainted_excluded_items": tainted_items,
    }
    if apply_digest:
        payload["shared_input_digest"] = apply_shared_input_digest(clean_open_items, t0)
    if outcomes is not None:
        payload["outcomes"] = outcomes
    return payload
