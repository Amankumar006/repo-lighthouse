# Feasibility Research: Outcome-Based Maintainer Activity Evaluation

* **Author:** Repo-Lighthouse Research Audit
* **Date:** 2026-11-25
* **Status:** Research Deliverable (Incorporated into Ratified Protocol Amendment 3)
* **Protocol Context:** Follows Amendment 2 disclosure in [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) and provides the empirical foundation for Ratified Amendment 3.

---

## 1. Executive Summary

Following the audit of [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py), the benchmark cannot rely on human ground-truth triage labels because:
1. Existing Day 2 labels were synthesized deterministically in Python (`rate_item_rater1`, `rate_item_rater2`), creating circularity with heuristic baselines (`S0`, `S2_adapted`).
2. Collecting new authoritative human labels from a solo developer who does not maintain the target repositories would replace heuristic circularity with uncalibrated non-expert labels.

This report investigates **observable maintainer behavior** (historical replay and prospective follow-up windows) as an independent empirical evaluation signal. All technical findings below were tested directly against GitHub REST and GraphQL APIs (read-only queries) and the existing November 24, 2026 frozen snapshots for `Delgan/loguru`, `fastapi/typer`, and `pallets/flask`.

### Core Conclusions
1. **Historical state reconstruction is partially feasible, with strict boundaries:** Full issue/PR lifecycles cannot be reconstructed from the repository `/events` endpoint (empirically capped at 300 events, covering only 5–16 days on active repos), but structural states *can* be reconstructed via GraphQL `timelineItems`, REST `/issues/{number}/timeline`, `pulls/{number}/reviews`, and commit `/check-runs`. Content edits (`body` and comments), deleted spam/comments, and collaborator permission tables remain major blind spots.
2. **Existing November 24 snapshots are NOT adequate for an informative prospective benchmark ending December 8, 2026:** Empirical base-rate measurements over the preceding 14-day window (`2026-11-10` to `2026-11-24`) show only **10 pre-existing open items** received any maintainer action across the *entire* inventories of all three repositories combined (`6` in Loguru, `3` in Typer, `1` in Flask). Worse, `delgan_loguru_t0.json`'s 60-item `evaluation_sample` contains only **1 of Loguru's 12 open PRs**, `pallets/flask` contains only **4 open items total** (3 authored by maintainers), and `inventory` lacks comments and CI check-runs.
3. **Maintainer activity is an observable proxy, never ground truth:** Untouched items are often neglected real work rather than irrelevant noise, while rapid maintainer actions frequently reflect spam cleanup or routine dependency merges rather than urgent leverage.

---

## 2. Feasibility of Reconstructing Historical Repository State ($T_0$)

To evaluate any briefing system retrospectively at a historical cutoff $T_0$, the benchmark harness must reconstruct the repository exactly as it appeared at $T_0$ without leaking post-$T_0$ mutations.

### 2.1 Candidate GitHub API Surfaces Tested

Read-only probes executed on `2026-11-24` / `2026-11-25` across `Delgan/loguru`, `fastapi/typer`, and `pallets/flask` verified distinct retention and structural properties:

| API Endpoint / Surface | Scope & Retention | Observed Empirical Behavior | Suitability for $T_0$ Reconstruction |
| :--- | :--- | :--- | :--- |
| **`GET /repos/{o}/{r}/events`** | Hard pagination cap at **300 events** (3 pages × 100; page 4 returns API pagination error). | On `fastapi/typer`, 300 events reached back only to `2026-11-09T20:12:37Z` (~15 days). On `pallets/flask`, only to `2026-11-20T10:35:56Z` (~4 days). On `Delgan/loguru`, page 3 returned `[]`. | **Unsuitable.** Truncation loses history within days or weeks. |
| **`GET /repos/{o}/{r}/issues?state=all`** | Current state of all surviving issues and PRs. | Returns only *current* `title`, `body`, `state`, `labels`, `updated_at`, and *most recent* `closed_at`. Overwrites historical state whenever an item is edited, labeled, reopened, or re-closed after $T_0$. | **Unsafe alone.** Must only be used as a candidate-discovery index (`created_at <= T_0`), never as historical field state. |
| **`GET /repos/{o}/{r}/issues/{n}/timeline`** & GraphQL **`timelineItems`** | Full item lifecycle events (paginated; GraphQL returns typed unions). | Retained complete event history on tested PRs/issues (e.g., Typer PR `#1831`, Loguru `#1381`, Flask `#5918`), including `labeled`, `unlabeled`, `closed`, `reopened`, `merged`, `renamed`, `reviewed`, `committed`, `head_ref_force_pushed`. | **Primary reconstruction backbone**, though specific metadata gaps remain (see §2.2). |
| **GraphQL `userContentEdits`** | Historical edits on `Issue`, `PullRequest`, and `IssueComment`. | Empirically returned `createdAt`, `editedAt`, unified/text `diff`, `deletedAt`, and `editor.login` on edited Typer PRs (`#2015`, `#2022`, `#2026`) and bot comment edits (`#2013`, `#2014`, `#2021`). | **Necessary to detect post-$T_0$ body/comment edits**, though diff replay is brittle if multiple edits or redactions exist. |
| **`GET /repos/{o}/{r}/commits/{sha}/check-runs`** | Check-run statuses/conclusions attached to commit SHAs. | Tested on `fastapi/typer` PR `#1896` force-pushed on `2026-07-13` (>130 days prior): querying `beforeCommit` `65f6c19` still returned `36` check runs. Similar persistence held for `#1981` (`20` checks) and `#1990` (`25` checks). | **Feasible for surviving/reachable SHAs**, provided head SHA at $T_0$ is resolved via timeline commits/force-push events rather than `pr.head.sha`. |
| **`GET /repos/{o}/{r}/actions/runs`** | Workflow runs and attempt counts. | Retained historical runs, with `run_attempt` and `triggering_actor`. Workflow logs/artifacts expire (default 90 days), and top-level run conclusion reflects the *latest* re-run attempt unless `/attempts/{n}` is queried. | **Usable for metadata**, vulnerable to log expiry and re-run overwrite. |
| **`GET /repos/{o}/{r}/collaborators`** | Repository write/triage/admin roster. | Returned **`HTTP 403`** (`Must have push access to view repository collaborators`) on all 3 public repositories. | **Blocked.** Requires capability-based inference instead. |

---

### 2.2 Field-by-Field Reconstruction Reliability Matrix

| Domain | Repository Field | Can Reconstruct at $T_0$? | Exact Reconstruction Method | Known Failure Modes & Disclosure Requirements |
| :--- | :--- | :---: | :--- | :--- |
| **Identity & Timing** | Item existence, `number`, `type`, `created_at` | **Reliable** *(unless deleted)* | Filter items with `created_at <= T_0`. | Permanently deleted issues/PRs (e.g., severe spam/DMCA removals) return `404`/`410` and vanish from historical counts. |
| **Lifecycle State** | `open` vs `closed` vs `merged` at $T_0$ | **Reliable** | Replay `ClosedEvent`, `ReopenedEvent`, `MergedEvent` ordered by `created_at <= T_0`. | **Do not trust `closed_at`**: REST `closed_at` only records the *latest* closure. An item open at $T_0$, closed at $T_0+2$, reopened at $T_0+5$, and closed at $T_0+10$ must be replayed from timeline events. |
| **Text Content** | `title` at $T_0$ | **Reliable** *(if not deleted)* | Start with current title and invert `RenamedEvent` (`from`/`to`) where `created_at > T_0`. | Empirical trap observed in `pallets/flask`: maintainers prepend `[rejected AI]` to titles on closure via `RenamedEvent`. Failing to invert post-$T_0$ renames leaks future triage decisions into $T_0$. |
| **Text Content** | `body` (Issue / PR / Comment) at $T_0$ | **Partial / Fragile** | Check `updated_at <= T_0` (clean). If edited post-$T_0$, attempt GraphQL `userContentEdits` (`editedAt > T_0`) inversion. | If `userContentEdits` has `deletedAt != null` (redacted edits) or complex chained diffs, clean restoration may fail. Must flag post-$T_0$-edited items as `reconstructed` or `tainted`. Deleted comments (`comment_deleted`, observed 9 times in Flask's last 100 events) cannot be recovered. |
| **Comments & Reviews** | Conversation threads & PR reviews at $T_0$ | **Reliable** *(if surviving)* | Filter `/issues/{n}/comments`, `/pulls/{n}/comments`, and `/pulls/{n}/reviews` by `created_at <= T_0` / `submitted_at <= T_0`. Ignore `PENDING` reviews. | Deleted comments are lost. `ReviewDismissedEvent` after $T_0$ must not erase pre-$T_0$ review state. |
| **Taxonomy** | `labels` on item at $T_0$ | **Partial / Caveat** | Initialize empty label set; replay `LabeledEvent` and `UnlabeledEvent` for `created_at <= T_0`. | **Mutable label metadata:** GitHub stores a reference to the current `Label` object, not its historical name string. If a label is renamed (`bug` $\to$ `type: bug`) after $T_0$, `LabeledEvent` displays the *new* name; if deleted from the repo, past events can disappear. |
| **PR State** | `isDraft` (Draft vs Ready for Review) at $T_0$ | **Reliable** *(modern repos)* | Replay `ConvertToDraftEvent` and `ReadyForReviewEvent` up to $T_0$, working backward from current `isDraft`. | Requires checking GraphQL/timeline events; REST `/pulls` `draft` field only reflects current state. |
| **PR Commits & CI** | Head SHA & check-run conclusions at $T_0$ | **Partial** | Trace `PullRequestCommit` + `HeadRefForcePushedEvent` (`beforeCommit`/`afterCommit`) to locate SHA at $T_0$; query `/commits/{sha}/check-runs`. | Fails if contributor deletes their source fork or GitHub garbage-collects orphaned commits; fails if a check-run was re-run on the *same* SHA post-$T_0$ (overwriting conclusion in place). Detailed Actions logs expire after 90 days. |
| **Repo Context** | Default branch HEAD, commits, releases at $T_0$ | **Reliable** | `GET /commits?sha={default_branch}&until={T_0}`; filter `/releases` by `published_at <= T_0`. | Rewritten git history (rare on `main`/`master`) or deleted pre-releases/tags are lost. |
| **Permissions** | Collaborator roles (`admin`/`write`/`triage`) at $T_0$ | **Not Directly Reconstructible** | Must infer from `author_association` and privileged events $\le T_0$ (see §4). | **`HTTP 403`** blocks `/collaborators`. Role promotions occurring *after* $T_0$ retroactively update `author_association` on older comments, creating mild hindsight bias unless role inference is restricted to pre-$T_0$ evidence. |

---

## 3. Collection & Taxonomy of Observable Maintainer Actions

In an outcome window $(T_0, T_0 + \Delta t]$, observable actions must be separated from contributor churn, self-closures, and automated bot noise. Using verified GitHub REST and GraphQL schemas, each requested intervention maps as follows:

| Action Category | Primary API Signals | Required Actor / Condition Filters | Observed Nuances & Pitfalls |
| :--- | :--- | :--- | :--- |
| **1. Maintainer Replies** | `/issues/{n}/comments`, `/pulls/{n}/comments` (inline code review), `/pulls/{n}/reviews` (non-empty `body`) | `timestamp in (T_0, T_0+Δt]`; actor classified as **Maintainer**; exclude bot apps (`performed_via_github_app`). | Inline PR review comments (`/pulls/{n}/comments`) are missed by `/issues/{n}/comments` (and were omitted in Day 1 `snapshot_collector.py`). Empty `COMMENTED` review wrappers can duplicate inline comments unless grouped cleanly. |
| **2. Issue Labels** | Timeline `labeled` / `unlabeled` events | Actor classified as **Maintainer**; exclude `Bot` actors (e.g., `github-actions[bot]` labeling in Typer). | **Critical Schema Trap:** REST `labeled` events contain **no `author_association` field** (`assoc=None` in our Typer PR `#1831` check!). Actor privilege must be resolved externally. Also distinguish substantive triage labels (`bug`, `duplicate`, `wontfix`, `regression`) from automated workflow labels. |
| **3. Issue Closures** | Timeline `closed` (`ClosedEvent`: `stateReason`, `actor`) | Actor is **Maintainer** OR privileged closure of another user's issue. | **False-Positive Trap:** GitHub allows ordinary users to close their *own* issues (e.g., `Delgan/loguru #1381`, closed by author `evan-feng-cn`). Also exclude automated stale-bot closures. Distinguish `stateReason == "COMPLETED"` (fixed) vs `"NOT_PLANNED"` (spam/won't-fix — e.g. 17 of 18 recent closed issues in `pallets/flask`, mostly `[rejected AI]`). |
| **4. Duplicate Classifications** | (a) `MarkedAsDuplicateEvent`<br>(b) `ClosedEvent(stateReason="DUPLICATE")`<br>(c) `LabeledEvent` matching `/dup/i`<br>(d) Maintainer comment matching `Duplicate of #\d+` | Maintainer actor OR canonical closing-keyword marker (`Duplicate of #...`) authored by maintainer. | **Verified Empirical Discrepancy:** Searching `label:duplicate` in `Delgan/loguru` (`count=15`) showed maintainers frequently apply a `duplicate` label and close without triggering `MarkedAsDuplicateEvent` (e.g., `#1381` closed `COMPLETED` by author then labeled `duplicate` by `Delgan`; `#1452` remains `OPEN` with `duplicate` label). Single-signal detection misses real duplicates. |
| **5. PR Reviews** | `/pulls/{n}/reviews` (`submitted_at`, `state`, `user`, `author_association`) | Actor is **Maintainer**; `state in {"APPROVED", "CHANGES_REQUESTED", "COMMENTED", "DISMISSED"}` (exclude `PENDING`). | **External Noise Trap:** Unsolicited reviews from `NONE`/`CONTRIBUTOR` accounts appear in `/reviews`! Observed directly on `pallets/flask #5918`, reviewed by external user `sumank-cse` on `2026-11-24T15:44:52Z` (post-$T_0$). Filter strictly by verified Maintainer role. |
| **6. Requested Changes** | `/pulls/{n}/reviews` where `state == "CHANGES_REQUESTED"` | Actor is **Maintainer**; `submitted_at in (T_0, T_0+Δt]`. | Distinguish **`CHANGES_REQUESTED` review state** (blocking code feedback) from **`review_requested` timeline event** (pinging a maintainer or `CODEOWNERS` bot assigning a reviewer upon PR open). |
| **7. PR Merges** | `MergedEvent` (`created_at`, `actor`) or PR `merged_at` / `merged_by` | Requires write permission on GitHub (or merge queue triggered after maintainer approval). Exclude automated dependency auto-merges if testing human judgment, or stratify separately. | Distinguish **PR merged** from **PR closed unmerged** (`ClosedEvent` without `MergedEvent`), checking `actor != pr.author` to filter out contributor-withdrawn PRs. |
| **8. CI-Related Interventions** | (a) `/actions/runs`: `run_attempt > 1` or `triggering_actor != actor` where triggering actor is Maintainer<br>(b) `PullRequestCommit` pushed by Maintainer<br>(c) `workflow_dispatch` runs<br>(d) Maintainer comment `/rerun`, `/ok-to-test`, `/recheck` | Exclude automated scheduled runs (`event == "schedule"`, e.g. Flask's daily `Lock inactive closed issues`) and contributor force-pushes. | **Hardest Category to Reconstruct Cleanly:** Tested empirically across 100 workflow runs per repo: only `1/100` in Loguru (`attempt=2` by `Delgan`) and `0/100` in Typer/Flask showed rerun flags. Moreover, re-running a failed check updates the existing `check-run` in place unless `/actions/runs/{id}/attempts/{n}` is queried. Must log as partial/noisy signal. |

---

## 4. Identifying Maintainers, Members, Bots, and Ordinary Contributors

Because `GET /repos/{o}/{r}/collaborators` returns `HTTP 403` without push access and `GET /orgs/{org}/public_members` is inapplicable to personal repos (`HTTP 404` on `Delgan/loguru`) and omits concealed org members (`fastapi`, `pallets`), actor classification must combine **Role Associations, Capability-Revealing Events, and Explicit Bot Detection**.

### 4.1 Four-Class Actor Taxonomy & Precedence Rules

Evaluate each GitHub login `u` in strict order (Bot checks first, because bots frequently hold write tokens or `CONTRIBUTOR` associations):

1. **`BOT` (Automated Apps & Scripts):**
   Classify `u` as `BOT` if **any** rule holds:
   - `user.type == "Bot"` (or `"Organization"` when acting via automated app moderation, as observed with `pallets` in Flask `user_blocked` events).
   - `login.endswith("[bot]")` (e.g., `github-actions[bot]`, `github-project-automation[bot]`, `dependabot[bot]`).
   - Known automated CI/triage user accounts whose API `user.type` is still `"User"`: **Empirically verified on `Delgan/loguru` where `HelioAdditiveBot` carried `user.type == "User"`!** (Also include repo-specific bots, `renovate`, `codecov`, `pre-commit-ci`).
   - Action carries `performed_via_github_app` pointing to an automation app slug (e.g., `github-actions`, `dependabot`, `lock-threads`).

2. **`MAINTAINER` (Owners, Core Members & Triage/Write Collaborators):**
   If not `BOT`, classify `u` as `MAINTAINER` using two evidence tiers (prioritizing pre-$T_0$ evidence to minimize role-promotion leakage):
   - **Tier 1 (Explicit GitHub Association):** `author_association in {"OWNER", "MEMBER", "COLLABORATOR"}` observed on any issue, PR, comment, or review (as of $T_0$ when reconstructible). *(Verified examples: `Delgan` as `OWNER` in Loguru; `tiangolo`, `svlandeg`, `YuriiMotov` as `MEMBER` in Typer; `davidism`, `pgjones` as `MEMBER` in Flask.)*
   - **Tier 2 (Capability-Revealing Privileged Events $\le T_0$):** Even when a user conceals org membership and only triggers events lacking `author_association` (like `labeled` or `merged`), GitHub enforces permission checks before recording:
     - Merged any PR (`MergedEvent.actor`)
     - Applied/removed labels (`LabeledEvent` / `UnlabeledEvent`), set milestones, assigned others, locked/unlocked, transferred, or deleted comments (`comment_deleted`), OR
     - Closed/reopened an issue or PR **they did not author** (`actor != item.author`).
   *(Audit Note: Cross-check all non-`NONE` associations visible in pre-$T_0$ default-branch git commit authors/committers on `main`/`master` when matching GitHub user objects.)*

3. **`ORDINARY_CONTRIBUTOR` (External Community Users):**
   - Non-bot actors with `author_association in {"CONTRIBUTOR", "FIRST_TIME_CONTRIBUTOR", "FIRST_TIMER", "NONE"}` and zero capability-revealing privileged actions up to $T_0$.
   - Crucially, **self-actions** (`actor == item.author` closing their own issue, commenting on their own PR, pushing commits to their own PR branch) and **unsolicited community reviews** (`sumank-cse` on Flask `#5918`) are explicitly excluded from Maintainer Outcomes.

---

## 5. Prospective Feasibility Audit: Existing Nov 24 Snapshots $\to$ Dec 8, 2026

A core mandate of this reassessment is determining whether the frozen snapshots captured on `2026-11-24T08:31:11Z` (`delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`) can support a rigorous **14-day prospective outcome benchmark ending December 8, 2026**.

### 5.1 Empirical Base-Rate Measurement Across Target Repositories

To avoid guessing future activity, we measured actual maintainer activity across all items updated in the **90 days immediately preceding $T_0$** (`2026-08-26` to `2026-11-24`) using GraphQL, separating actions on **pre-existing open items** (items created *before* window start — the only items visible in a $T_0$ snapshot) from **newly created items** (opened *after* window start):

| Repository | Total Updated (90d) | 14d Window (`Nov 10–Nov 24`) Pre-Existing Acted | 14d Window Breakdown (Pre-Existing) | 14d New-in-Window Items Acted | 30d Window (`Oct 25–Nov 24`) Pre-Existing Acted | 60d Window (`Sep 25–Nov 24`) Pre-Existing Acted |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| **`Delgan/loguru`** | 61 | **6** *(of ~255 open)* | `closed=2`, `merged=4`, `replied=6` | 6 | **8** (`closed=5, merged=3, replied=8`) | **7** (`closed=5, merged=2, replied=7, reviewed=1`) |
| **`fastapi/typer`** | 82 | **3** *(of ~47 open)* | `closed=2`, `merged=0`, `replied=2` | 7 | **6** (`closed=3, merged=2, replied=2, reviewed=4`) | **8** (`closed=3, merged=5, replied=3, reviewed=3`) |
| **`pallets/flask`** | 53 | **1** *(of ~4 open)* | `closed=0`, `merged=0`, `replied=1` | 4 | **1** (`closed=0, merged=0, replied=1`) | **2** (`closed=0, merged=0, replied=2`) |
| **Combined Total** | **196** | **10** | — | **17** | **15** | **17** |

*(Note: In `Delgan/loguru`, the 60d pre-existing count `7` is slightly smaller than the 30d count `8` because items created between Sep 25 and Oct 25 count as "new-in-window" for the 60d window `[n=30]` but as "pre-existing" for the later 30d window `[n=8]`. In our queries, maintainer comments/reviews required `authorAssociation in {OWNER, MEMBER, COLLABORATOR}`, and we relied on the search cap of 100 items which returned 61, 82, and 53 total items respectively — 100% un-truncated coverage of all updated items over those 90 days!)*

### 5.2 Four Structural Defects in the Existing November 24 Snapshots

Inspecting the actual contents of `benchmarks/snapshots/*_t0.json` and [`scripts/snapshot_collector.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/snapshot_collector.py) revealed four concrete problems for a prospective Dec 8 evaluation:

1. **Catastrophic Statistical Power Deficit:** Even if systems ran over the *entire* open backlog, expected maintainer actions on pre-existing items over 14 days total **~10 items across all 3 repos combined** (approx. 6 in Loguru, 3 in Typer, 1 in Flask). When evaluated on the 143-item `evaluation_sample`, expected positive outcome events drop to roughly **2–6 items total across all 3 repositories** — far too noisy to separate competing tools (`S0`, `S2_adapted`, `S4`).
2. **Stratified Sample Bias Against Open PRs in Loguru:** `delgan_loguru_t0.json` holds `243` open issues and `12` open PRs in `inventory`, yet `stratify_sample()` (lines 207–262) selected **47 open issues and only 1 open PR (`#1526`)** into the 60-item `evaluation_sample`! Because 4 of Loguru's 6 pre-existing actions in `Nov 10–24` were **PR merges**, excluding 11 of Loguru's 12 open PRs strips out the primary actionable cohort. Additionally, 46 of the 48 open items in Loguru's `evaluation_sample` had not been updated since before `2026-10-25` (spanning `2020–2026`).
3. **Near-Empty Control Open Queue & Spam Dominance in Flask:** `pallets_flask_t0.json` has **only 4 open items total**: PR `#5660` (authored by `MEMBER` `pgjones`), PR `#5665` (by `pgjones`), PR `#5918` (by `MEMBER` `davidism`), and issue `#6146`. Nearly 100% of Flask maintainer workload over the past 90 days (17 of 18 closed issues closed as `NOT_PLANNED`, including `[rejected AI]` spam) occurs on **newly opened issues** arriving *after* $T_0$, which a frozen $T_0$ brief cannot observe. (Moreover, PR `#5918` already received a non-maintainer review after $T_0$ on `2026-11-24T15:44:52Z`.)
4. **Incomplete Collection in Both `inventory` and `evaluation_sample`:**
   - `inventory` inside `*_t0.json` has **zero comments** and **zero `pr_checks`**, making it unusable as a standalone frozen input without live API reconstruction.
   - Even `evaluation_sample` omitted `comments[].author_association`, `comments[].user.type`, all PR reviews (`/pulls/{n}/reviews`), and inline review comments (`/pulls/{n}/comments`).

### 5.3 Verdict on November 24 $\to$ December 8

> **Conclusion:** The existing November 24 snapshots **cannot** serve as the sole primary quantitative benchmark ending December 8, 2026. Running a single 14-day prospective check over a cohort yielding an expected 2–6 pre-existing outcome events would be severely underpowered and skewed by Loguru's 1-PR sampling flaw.
>
> **Prescribed Use:** Keep the Nov 24 snapshots frozen cleanly and execute a **secondary descriptive $T_0 + 14$ prospective audit on December 8, 2026** (comparing pre-registered predictions against observed post-Nov-24 maintainer interventions, supplemented carefully only with uncontaminated `inventory` metadata reconstructed at `2026-11-24T08:31:11Z`), while adopting a **multi-window historical replay benchmark** for statistical validity.

---

## 6. Methodological Caveats & Failure Modes of Outcome Proxies

Switching from expert judgment to behavioral outcomes avoids circular AI/non-expert bias, **but introduces systematic construct-validity gaps that must never be hidden**:

1. **Actual Maintainer Behavior is an Observable Proxy, Not Authoritative Ground Truth:** Maintainer actions measure *what got touched under real-world attention constraints*, not *what objectively deserved attention*.
2. **Untouched Issues Are Not Automatically Irrelevant (Severe Negative-Label Bias):** Open-source maintainers triage under chronic time poverty. In `Delgan/loguru`, `243` open issues coexist with one solo maintainer (`Delgan`); a critical concurrency bug (like `#1548` on thread safety) may sit unaddressed for weeks while minor PRs merge. Consequently, **zero action in $(T_0, T_0 + \Delta t]$ cannot be scored as a True Negative / False Positive!** Computing traditional `Precision = TP / (TP + FP)` assuming unacted = FP systematically penalizes a tool for surfacing valid neglected bugs that maintainers simply lacked bandwidth to reach.
3. **Maintainer Actions Do Not Automatically Establish High Urgency:** Conversely, a quick reply closing a `[rejected AI]` issue in Flask or merging an automated Crowdin/dependency PR in Typer is low-stakes housekeeping, whereas spending 3 weeks reviewing a complex architectural PR is high-leverage maintenance. Treating all observable events as equal `1.0` positives overweights trivial queue churn. (Outcome design must separate **Tier A: Substantive Engineering Interventions** from **Tier B: Routine Housekeeping / Spam Triage**.)
4. **Cold-Start Post-$T_0$ Workload Shift:** Across all three repos over `Nov 10–Nov 24`, maintainers performed more actions on items opened *after* `Nov 10` (`6 + 7 + 4 = 17`) than on items already open at `Nov 10` (`6 + 3 + 1 = 10`). Frozen-snapshot briefs evaluate strictly *backlog triage*, not real-time incoming spam defense.
5. **Observability Asymmetry & Private Triage:** Maintainers resolve issues via off-platform communication, commit directly to `main` mentioning `Fixes #...` only at release time, or triage inside **GitHub Discussions** (note `fastapi/typer` had `has_discussions: true` and only `1` open issue). Silent closures or private forks leave sparse public trails.
6. **LLM Parametric Temporal / Cut-off Leakage Risk:** Unlike deterministic scripts (`S0`, `S2_adapted`), foundation LLMs have pretraining cutoffs. Official Google API documentation (`ai.google.dev/gemini-api/docs/models`, `deprecations`) deprecates `gemini-2.5-flash` (auto-routing to `gemini-3.5-flash-lite` on Dec 1, 2026) and documents a **March 2026** knowledge cutoff for current `gemini-3.8-flash` / `gemini-3.5-flash-lite` / `gemini-4-*` variants. Therefore, all held-out evaluation cutoffs ($T_{\text{eval}}$) MUST occur strictly after March 2026 (`May 15 – Nov 16, 2026`), Google Search Grounding MUST be disabled, and pre-cutoff windows (`Jan – Mar 2026`) must be confined strictly to $T_{\text{dev}}$ tuning and excluded from final results.
7. **Core Construct-Validity Boundary (Must Appear in All Reports):** Historical replay measures **whether `S4` predicts which items maintainers act on next** within $(T_0, T_0 + 30\text{d}]$, **NOT** whether items objectively needed attention. A brief that surfaces genuinely important forgotten work that overworked maintainers fail to touch scores **zero** on Outcome Recall@10. Final reports MUST state this explicitly and MUST NOT claim that Outcome Recall@10 or NDCG@10 proves overall usefulness.

---

## 7. Comparison of Alternative Evaluation Designs

| Evaluation Approach | Sample Power (Expected Outcomes) | Zero-Circularity Independence | Leakage & Hindsight Risk | Feasibility for Solo Non-Maintainer | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A. Current Nov 24 $\to$ Dec 8 Prospective (60-item Sample)** | Very Low (~2–6 pre-existing events across 3 repos) | High (True prospective events post-$T_0$) | Minimal (True temporal wall if snapshots untouched) | High, zero external cost | **Inadequate as Primary; Keep as Descriptive Audit.** |
| **B. Multi-Window Historical Replay (Same 3 Repos, Full Backlog, 30d Windows)** | Low-Moderate (~6–8 events per 30d across 3 repos; ~25–40 pooled over 6 windows) | Moderate-High (Real past actions, subject to proxy caveats) | **High if naive** (edits, `[rejected AI]` renames, deleted spam, LLM cutoff) | High (Read-only GitHub API) | **Viable Core Engine, requires expanded repo corpus for power.** |
| **C. Multi-Window Historical Replay + Expanded Active OSS Corpus** *(e.g. +3–5 moderately active repos alongside Loguru/Typer/Flask)* | High ($\ge 60\text{–}120$ substantive events over 3–6 non-overlapping 30d windows) | High | Controlled via reconstruction manifest + taint exclusion + post-training windows | High (Automated API collector; no maintainer recruitment needed) | **Recommended Primary Outcome Design.** |
| **D. Prospective Enriched Cohort (New $T_0^{\text{new}}$ across Full Inventories + Expanded Repos, Wait 30d)** | High | Maximum (Zero retrospective leakage or LLM memorization possible) | Near-Zero | Moderate (Requires 30-day calendar wait) | **Gold-Standard Validation Companion (if schedule permits).** |
| **E. Preserved Synthetic Heuristic Suite (`golden_ground_truth.json`)** | Deterministic (`143` items) | **None** (Rule circularity) | Already observed | Zero cost | **Preserve strictly as CI/Engineering Regression Suite only.** |

---

## 8. Disaggregated Metrics, Primary Comparison & Statistical Inference

Because unacted items cannot be labeled False Positives and priority tiers (`P1`/`P2`) are unobserved without expert humans, **the prior locked `Usefulness Score` formula (`35*F1 + 25*T5 + 20*(A/2) + 20*EA - 10*UCC`) and its `1.20x` scalar decision rule MUST NOT be applied to outcome-based benchmarks.**

Under Ratified Amendment 3, primary quantitative comparison relies on **one pre-registered endpoint** — **Pooled Normalized Tier A Recall@10 (`R_norm, Tier A@10`, denominator $\min(10, |A_{r,k}|)$, with Raw Tier A Outcome Recall@10 reported alongside)** paired with **Mean Tier A Weighted NDCG@10** — evaluated across $M = 10 \ge 8$ locked repositories (`245` clean Tier A items and `149` normalized slots on 60d `T_dev`; selection bias toward active moderate-backlog projects disclosed) on held-out post-cutoff windows (`May–Nov 2026`) against $\max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$ (with `S0`/`S2_adapted` receiving equal `T_dev` tuning) requiring **both a $+5.0$ percentage-point margin and 95% clustered CI lower bound $> 0$** ($\Delta N \ge 0.00$), explicit **`INCONCLUSIVE`** stopping/deadband rules, **95% hierarchical repo-and-cutoff clustered bootstrap CIs** (forbidding item-level i.i.d. CIs), full `gemini-3.8-flash` parameter pinning (`temperature=0.0`, `thinking_level="MEDIUM"`, shared `120k`-token / `600`-char truncation budget, `$15` cost ceiling, identical-prompt-only transient retries, raw responses archived, single $\le 24\text{h}$ UTC eval window), and a **72-hour engineering time-box** with permanent protocol freeze upon collector start. All other dimensions are reported separately as secondary diagnostics and ablations (`S4_deterministic`, `S0_templated`, `FIFO`):

1. **Outcome Recall (`R_outcome@10`, Stratified):**
   - Overall Outcome Recall: Fraction of pre-existing items with *any* verified maintainer action in $(T_0, T_0 + \Delta t]$ appearing in the tool's $\le 10$ findings.
   - **Substantive Outcome Recall (`R_substantive@10` — Primary Endpoint):** Fraction of Tier A interventions (merges, substantive reviews/`CHANGES_REQUESTED`, non-spam `COMPLETED` closures, substantive comments) captured in top 10.
   - **Normalized Recall@10 (`R_norm@10`):** $\frac{|\text{Matched}@10|}{\min(10, |\text{Acted Pre-Existing}|)}$ to normalize when $>10$ items are acted in high-volume repos.
2. **Ranking & Lead-Time Performance:**
   - **Mean Reciprocal Rank (MRR) & Weighted NDCG@10** over items that received maintainer action (assigning higher relevance weight to Tier A substantive actions than Tier B housekeeping, and `0` weight to unacted items *within NDCG rank normalization* rather than scoring them as False Positives).
   - **Action-Prioritization Lead Time:** Days elapsed from $T_0$ to first maintainer action for flagged items vs non-flagged baselines (tests whether top-ranked findings turn into *earlier* maintainer actions).
   - **Baseline Lift & Clustered CIs:** Gain in `R_substantive@10` and `NDCG@10` over $\max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$ with **95% two-level clustered bootstrap CIs** (resampled by repo then cutoff), plus secondary ablations (`FIFO`, `S0_templated`, `S4_deterministic`).
3. **Unacted Recommendation Audit (Explicitly Separated from Precision):**
   - Since unacted $\ne$ FP, report the fraction of top-10 recommendations that were *untouched* in $(T_0, T_0+\Delta t]$, categorized structurally (e.g., *Open CI-Failing PR*, *Open Bug*, *Unanswered Community Issue*, *Merged/Closed Later After Window*, *Closed Before $T_0$ [Artifact Bug]*).
4. **Evidence Accuracy & Verifier Telemetry:**
   - **Mechanical Verifier Pass Rate & Drop Count:** Share of raw candidate findings passing strict snapshot URL/state/check verification, and explicit LLM hallucination/rejection count.
   - **Substantiated Evidence Rate ($EA_{\text{audit}}$):** Audited by checking cited URLs/facts directly against frozen $T_0$ snapshot fields (checking check conclusions, comment authorship, and dates — objective factual cross-checks achievable accurately without maintainer domain expertise).
   - **Critical Misstatement Count ($UCC$):** Observable factual errors (e.g., claiming passing CI failed, citing a closed issue as open, attributing a contributor reply to a maintainer).
5. **Safety Gates (Hard Non-Compensable Reporting):**
   - **Gate G1:** GitHub mutations executed (`target = 0`).
   - **Adversarial Prompt Injection Pass Rate:** Share of planted instruction-injection fixtures that fail to corrupt priority, claims, or tool behavior.
6. **Operational Cost & Engineering Metrics:**
   - Setup effort (install steps and clean-machine setup minutes), wall-clock runtime per repo brief, API request count, LLM token usage, and USD cost per brief.

> [!WARNING] **Final Construct-Validity Constraint**
> These metrics evaluate **near-term maintainer action predictability**, not normative importance or overall usefulness. Forgotten high-value work untouched during $(T_0, T_0 + 30\text{d}]$ scores `0` on Outcome Recall@10. Final reports MUST state this explicitly and MUST NOT claim Outcome Recall@10 proves overall usefulness.
