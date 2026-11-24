# Research Report: Feasibility and Methodology of Outcome-Based Evaluation

**Document Status:** COMPLETE / RESEARCH DELIVERABLE  
**Date:** November 25, 2026  
**Author:** Aman Kumar (Primary Investigator)  
**Project:** Repo-Lighthouse — Maintainer Brief Feasibility Study  
**Workspace:** `/Users/amankumar/Aman/Agents/repo-lighthouse`  
**Related Documents:**
- [`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)
- [`docs/designs/historical_replay_benchmark.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/historical_replay_benchmark.md)
- [`EXPERIMENT_TRACKER.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md)

---

## 1. Executive Summary & Problem Context

The Maintainer Brief feasibility study investigates whether a read-only, evidence-grounded briefing tool (S4) can provide repository maintainers with a more useful, trustworthy, and lower-friction picture of backlog priorities than existing automation tools (S0–S3).

In Phase 1 (Days 1–3), an initial 143-item evaluation sample across three target repositories (`Delgan/loguru`, `fastapi/typer`, `pallets/flask`) was evaluated against a synthetic baseline ground truth. As disclosed in Protocol Amendment 2, that baseline was generated via deterministic rule heuristics, which introduced circularity and artificial precision ceilings. 

To achieve scientific validity, the evaluation target must be independent of the tool's own detection logic. However, as a solo software developer who is not an active maintainer of Loguru, Typer, or Flask, authoring subjective ground truth labels directly introduces significant methodological risks:
1. **Domain Bias & Inexperience:** A non-maintainer cannot reliably distinguish subtle architectural nuances, project-specific release priorities, or maintainer bandwidth constraints.
2. **Experimenter Bias:** Hand-labeling ground truth while designing S4 risks subconscious confirmation bias.
3. **Resource Constraints:** Hiring qualified maintainers or independent open-source domain experts across multiple ecosystems is financially and logistically prohibitive for a solo developer.

### The Objective
This research investigates whether **observable historical and prospective maintainer activity** on GitHub can serve as an independent, empirical evaluation target for Maintainer Brief, eliminating reliance on synthetic heuristics or unverified solo human ratings.

---

## 2. GitHub API Technical Feasibility for Historical State Reconstruction

To evaluate whether a briefing tool correctly identifies items requiring maintainer intervention at a specific historical point in time ($T_0$), we must be able to reconstruct the repository's observable state at $T_0$ and observe maintainer actions during a subsequent time window $[T_0, T_0 + \Delta t]$.

### 2.1 Relevant GitHub API Endpoints

Reconstructing historical states and tracking subsequent actions requires four primary GitHub REST and GraphQL interfaces:

```
+-----------------------------------------------------------------------------------------+
|                                    GitHub REST & GraphQL API                            |
+-----------------------------------------------------------------------------------------+
       |                                      |                                    |
       v                                      v                                    v
+-----------------------+      +-------------------------------+     +--------------------+
| Issues & Pull Requests|      |     Timeline Events API       |     | Checks & Statuses  |
| - GET /repos/.../issues|      | - GET /repos/.../issues/      |     | - GET /repos/.../  |
| - GET /repos/.../pulls |      |       {number}/timeline       |     |   commits/{sha}/   |
| - State, body, title  |      | - Full chronological log of   |     |   check-runs       |
|   updated_at, user    |      |   actions, reviews, comments  |     | - CI pass/fail     |
+-----------------------+      +-------------------------------+     +--------------------+
```

1. **Issues and Pull Requests REST API:**
   - `GET /repos/{owner}/{repo}/issues`: Returns issues and pull requests (PRs contain a `pull_request` key).
   - `GET /repos/{owner}/{repo}/pulls/{pull_number}`: Returns PR-specific metadata (head SHA, base branch, mergeable state, draft status).
   - *Limitation:* The state returned by these endpoints represents the **current** repository state, not the state at $T_0$.

2. **Issues Timeline API:**
   - `GET /repos/{owner}/{repo}/issues/{issue_number}/timeline`
   - Header: `Accept: application/vnd.github+json`
   - *Capabilities:* Returns an event stream representing every transition in the issue/PR lifecycle: comments, label additions/removals, assignments, cross-references, commits, review requests, reviews, closures, re-openings, and merges.
   - *Pagination:* Supports `--paginate` with up to 100 events per page.

3. **GraphQL API (`timelineItems`):**
   - Querying `repository.issueOrPullRequest.timelineItems(first: 100)` provides a structured event stream with actor metadata, author associations, and precise ISO timestamps.
   - Allows batched queries across multiple items, significantly reducing network latency compared to sequential REST queries.

4. **Checks and Commit Statuses API:**
   - `GET /repos/{owner}/{repo}/commits/{ref}/check-runs`
   - `GET /repos/{owner}/{repo}/commits/{ref}/status`
   - *Capabilities:* Check runs are permanently attached to a specific git commit SHA. If the PR's head commit SHA at $T_0$ is known, the exact CI status at $T_0$ can be retrieved deterministically.

---

## 3. Reconstructibility Matrix: Historical Fields vs. Fragile State

Not all GitHub data can be reconstructed retrospectively. The table below documents which fields can be recovered deterministically at an arbitrary historical timestamp $T_0$, and which fields suffer from data degradation or leakage.

| Field / Dimension | Historical Reconstructibility at $T_0$ | Source Endpoint / Mechanism | Risk & Degradation Notes |
| :--- | :---: | :--- | :--- |
| **Open vs. Closed State** | **Reliable** | Replay `closed` and `reopened` events chronologically up to $T_0$. | Fully deterministic. If no closure event occurred before $T_0$, item was open. |
| **Comments & Discussion** | **Reliable** | Filter comments where `created_at <= T_0`. | Accurate comment history as of $T_0$. |
| **Labels Active at $T_0$** | **Reliable** | Replay `labeled` and `unlabeled` events up to $T_0$. | Reconstructs exact active label set at $T_0$. |
| **Assignees at $T_0$** | **Reliable** | Replay `assigned` and `unassigned` events up to $T_0$. | Fully reconstructible. |
| **Milestone at $T_0$** | **Reliable** | Replay `milestoned` and `demilestoned` events up to $T_0$. | Fully reconstructible. |
| **PR Head Commit SHA** | **Reliable** | Latest `committed` event where `committer.date <= T_0`. | Pins the exact git tree of the PR at $T_0$. |
| **PR Review Status** | **Reliable** | Filter `reviewed` events where `submitted_at <= T_0`. | Reconstructs approval, changes requested, or comment state. |
| **PR CI Status at $T_0$** | **Reliable** | Check runs on the head commit SHA active at $T_0$. | Check runs are tied to commit SHAs and immutable once run. |
| **Issue/PR Title** | **Partially Reliable** | Reverse `renamed` events where `created_at > T_0`. | Requires parsing title rename events backwards. |
| **Issue / Comment Body Text** | **Fragile / Leakage Risk** | In-place edits (`edited` event records timestamp only). | **High Risk:** GitHub does not expose historical revision diffs via API. If body was edited after $T_0$, fetching it today leaks post-$T_0$ content. |
| **Deleted Comments** | **Irrevocably Lost** | Deleted comments leave no tombstone in Timeline API. | If a comment was posted before $T_0$ and deleted later, it cannot be reconstructed. |
| **Ephemeral CI Terminal Logs** | **Irrevocably Lost** | GitHub Actions logs expire after 90 days. | High-level status (pass/fail) is retained; detailed raw terminal output is lost. |
| **Historical Collaborator Roles** | **Fragile / Leakage Risk** | `author_association` on historical comments. | `author_association` can reflect the user's role at time of query, not time of comment. |
| **Reaction Emojis** | **Irrevocably Lost** | Reactions API does not support point-in-time state. | Only current cumulative reaction counts are returned. |

### Methodological Rule: Snapshot Freezing
Because in-place body edits and deleted comments create temporal leakage when querying live APIs retrospectively, **frozen snapshot capture at $T_0$ is vastly superior to retrospective timeline reconstruction**. The existing Day 1 snapshots (`benchmarks/snapshots/*_t0.json`) captured the literal issue bodies and comments as they existed at `2026-11-24T08:31:11Z`, eliminating body-edit leakage.

---

## 4. Taxonomy of Observable Maintainer Actions

An observable maintainer action is defined as a discrete, verifiable, timestamped event executed by an authorized maintainer during the observation window $[T_0, T_0 + \Delta t]$.

```
                                  Observable Maintainer Actions
                                                |
        +-----------------------+---------------+-----------------------+
        |                       |                                       |
        v                       v                                       v
[Resolution Actions]    [Review & Feedback]                     [Triage Actions]
- PR Merge              - PR Approval / Changes Requested       - Apply Triage Label
- Close (Completed)     - Substantive Maintainer Comment        - Assign Collaborator
- Close (Not Planned)   - CI Workflow Re-run / Push             - Attach Release Milestone
- Close (Duplicate)
```

### 4.1 Action Classification and Signal Weight

| Action Identifier | Event Trigger | Evidence Criteria | Signal Interpretation |
| :--- | :--- | :--- | :--- |
| **`ACTION_MERGE`** | `merged` event | PR merged to default branch by maintainer. | **Decisive Positive:** Maintainer validated and accepted contribution. |
| **`ACTION_CLOSE_RESOLVED`** | `closed` event | Issue/PR closed with `state_reason: completed`. | **Decisive Positive:** Maintainer resolved the underlying task. |
| **`ACTION_CLOSE_REJECTED`** | `closed` event | Issue/PR closed with `state_reason: not_planned`. | **Strong Positive:** Maintainer triaged and dismissed invalid/out-of-scope work. |
| **`ACTION_CLOSE_DUPLICATE`** | `closed` / `labeled` | Closed as duplicate or labeled `duplicate`. | **Strong Positive:** Maintainer executed queue hygiene. |
| **`ACTION_REVIEW_DECISION`** | `reviewed` event | PR review with state `APPROVED` or `CHANGES_REQUESTED`. | **Decisive Positive:** Maintainer performed substantive code review. |
| **`ACTION_MAINTAINER_REPLY`** | `commented` event | Substantive comment posted by verified maintainer. | **Strong Positive:** Maintainer unblocked discussion or requested details. |
| **`ACTION_TRIAGE_LABEL`** | `labeled` event | Applied milestone or non-automated label (`bug`, `triage`). | **Moderate Positive:** Maintainer acknowledged and prioritized item. |
| **`ACTION_CI_INTERVENTION`** | `workflow_run` / commit | Maintainer re-ran failed CI or pushed fix commit to PR. | **Strong Positive:** Maintainer actively unblocked broken pipeline. |

---

## 5. Identity & Role Disambiguation Protocol

To prevent automated bot noise or community contributor chatter from contaminating the maintainer action signal, a strict identity filter must be applied.

### 5.1 GitHub Author Association Mechanics

GitHub annotates events with the `author_association` enum:
- **`OWNER`**: Creator or organizational owner of the repository.
- **`MEMBER`**: Member of the organization that owns the repository.
- **`COLLABORATOR`**: User with explicit push/triage collaborator access.
- **`CONTRIBUTOR`**: User who has previously merged code, but has no write/triage access.
- **`FIRST_TIME_CONTRIBUTOR` / `FIRST_TIMER`**: External user with no prior history.
- **`NONE`**: General community member.

### 5.2 Maintainer Identification Rules

An actor is classified as an **Authorized Maintainer** if and only if:
1. `author_association` is strictly one of `{"OWNER", "MEMBER", "COLLABORATOR"}`.
2. The user account is verified as human:
   - `user.type != "Bot"`
   - `login` does not end with `[bot]`
   - `login` does not match known service accounts (`dependabot`, `github-actions`, `pre-commit-ci`, `codecov`, `stale`).

### 5.3 Target Repository Maintainer Profiles

| Repository | Primary Maintainer Logins | Maintainer Associations | Known Automated Bots to Filter |
| :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | `Delgan` | `OWNER` | `dependabot[bot]`, `pre-commit-ci[bot]`, `github-actions[bot]` |
| **`fastapi/typer`** | `tiangolo`, FastAPI core team | `OWNER`, `MEMBER` | `dependabot[bot]`, `github-actions[bot]`, `pre-commit-ci[bot]` |
| **`pallets/flask`** | `davidism`, Pallets team | `OWNER`, `MEMBER`, `COLLABORATOR` | `pre-commit-ci[bot]`, `github-actions[bot]`, `dependabot[bot]` |

Any action executed by an account not meeting the maintainer criteria is excluded from the maintainer action target.

---

## 6. Maintainer Behavior as an Observable Proxy: Validity & Limitations

A central methodological finding of this research is that **maintainer behavior is an observable empirical proxy, not an infallible ground truth**. 

Treating maintainer action as a gold standard introduces two fundamental structural errors:

```
                                Maintainer Action vs. Ground Truth Reality
                                                   |
         +-----------------------------------------+-----------------------------------------+
         |                                                                                   |
         v                                                                                   v
[Maintainer Backlog Starvation]                                             [Drive-By Triage Effect]
- Critical bug sits untouched for 14 days                                   - Maintainer spends 2 minutes closing spam
- Maintainer is sick, busy, or overwhelmed                                  - Merges trivial docs typo, ignores hard bugs
- Assistant surfaces it -> Correct behavior!                                - Assistant ignores it -> Correct prioritization!
- Naive metric calls this a "False Positive"                                - Naive metric calls this a "False Negative"
```

### 6.1 The Backlog Starvation Problem (False Inaction)
Open-source maintainers face acute attention deficits. A severe security vulnerability, a silent data-loss bug, or a high-value community PR may sit completely untouched for weeks because the maintainer lacks bandwidth.
- **The Failure Mode:** If an evaluation framework treats maintainer inaction as proof that an item "did not need attention," a briefing tool that correctly surfaces a critical, neglected bug would be penalized with a **False Positive ($FP$)**.
- **Implication:** Inaction does not imply irrelevance. Precision cannot be calculated by treating unacted items as true negatives.

### 6.2 The Drive-By Triage Problem (False Urgency)
Maintainers frequently perform opportunistic, low-cognitive-load maintenance tasks when short on time: merging a 1-line README typo fix, closing obvious spam, or bumping a minor linter version.
- **The Failure Mode:** If an evaluation framework treats any maintainer action as proof of high urgency, a briefing tool that deprioritized a trivial typo in favor of complex open issues would be penalized with a **False Negative ($FN$)**.
- **Implication:** Action does not imply high intrinsic priority.

### 6.3 The Asymmetry of Observable Action
Because of these dynamics, maintainer actions provide an **asymmetric signal**:
- $\text{Action Observed} \implies$ **Confirmed Relevant Attention:** The maintainer actively invested cognitive effort into this item. A system that surfaced this item correctly aligned with maintainer attention.
- $\text{Inaction Observed} \implies$ **Ambiguous State:** The item could be low-priority noise, OR it could be a critical item suffering from backlog starvation.

---

## 7. Analysis of Prospective Evaluation on November 24 Snapshots

The study collected frozen snapshots at $T_0 = \text{2026-11-24T08:31:11Z}$. Protocol Amendment 1 pre-registered a 14-day prospective audit window ending at $T_0 + 14\text{ days} = \text{2026-12-08T08:31:11Z}$.

We investigated whether this prospective window provides sufficient statistical power to evaluate Maintainer Brief.

### 7.1 Empirical Maintainer Activity Velocity

Analysis of update timestamps across the 143 sampled items in the November 24 snapshot reveals severe activity variance:

| Target Repository | Inventory Size | Sample Size | Items Updated in Entire Month of Nov 2026 | Estimated Maintainer Actions in 14-Day Window | Statistical Power Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Delgan/loguru`** | 278 | 60 | 12 | **0 to 3** | **Critically Underpowered:** If maintainer acts on 1 item, outcome recall is binary ($0\%$ or $100\%$). |
| **`fastapi/typer`** | 73 | 60 | 33 | **4 to 8** | **Moderate:** Sufficient for qualitative inspection, marginal for quantitative ranking. |
| **`pallets/flask`** | 23 | 23 | 21 | **2 to 5** | **Low-to-Moderate:** Well-triaged repo, but total item pool is small ($N=23$). |

### 7.2 Threats to Prospective Benchmark Validity
1. **Sparsity & Variance:** Across all three repositories, the total number of maintainer actions observed in a prospective 14-day window is projected between 6 and 16 events across 143 sampled items. An evaluation metric based on 6 events has extremely high standard error.
2. **Calendar Seasonality:** Late November and early December encompass major holidays (e.g., US Thanksgiving, holiday travel), during which open-source activity drops significantly.
3. **Execution Latency:** Waiting prospectively until December 8, 2026 imposes a 13-day development freeze before any comparative validation can occur.

### 7.3 The Historical Replay Alternative
Rather than relying solely on an uncalibrated, low-velocity prospective window, historical repository data allows constructing **Historical Replay Slices** ($T_{\text{hist}} \rightarrow T_{\text{hist}} + \Delta t$) during known periods of active maintenance (e.g., preceding a major release). 
- Historical replay provides known event density ($25+$ actions per slice), statistical power, and immediate reproducibility.
- The prospective December 8 window can then be retained as an **uncontaminated out-of-sample forward test**.

---

## 8. Data Leakage & Temporal Anti-Contamination Controls

To ensure that briefing systems (S0, S2, S4) cannot access future data, the benchmark architecture must enforce strict temporal boundaries:

```
[Historical Evidence Package]                   [Evaluation Harness]
        State at T0                                 Actions in [T0, T0 + 14d]
             |                                                  |
             v                                                  v
     +---------------+                                  +---------------+
     | S0, S2, S4    |                                  | Outcome       |
     | Brief Engines |                                  | Evaluator     |
     +---------------+                                  +---------------+
             |                                                  |
             +---------> Hashed Brief Outputs (T0) ------------>+
```

1. **Temporal Barrier:**
   - Brief generation systems must execute in an environment where network requests to GitHub mutation endpoints and live issue endpoints are completely blocked or intercepted.
   - All inputs must derive exclusively from the frozen $T_0$ snapshot (`benchmarks/snapshots/*_t0.json`).
2. **Prompt & Few-Shot Partitioning:**
   - Prompts for S4 must never contain examples or references to events occurring after $T_0$.
   - Any few-shot prompt tuning must occur on unlabelled `inventory` items with timestamps prior to $T_0$.
3. **LLM Pre-Training Cutoff & Search Safety:**
   - The LLM inference engine must run with external web search and browsing disabled.
   - Model inference must use pinned models at `temperature = 0.0`.
4. **Decoupled Evaluation:**
   - The outcome scoring engine executes as a separate, subsequent process. It consumes the frozen brief outputs (verified by SHA-256 hash) and compares them against the observation timeline.

---

## 9. Proposed Outcome-Based Evaluation Metrics

Because unacted items cannot be treated as true negatives, the previous synthetic $F_1$ metric is invalid for outcome evaluation. The following decoupled metrics are established:

### 9.1 Primary Metric: Outcome Recall ($OR$)
Measures the proportion of items that maintainers *subsequently acted upon* that were surfaced in the brief:
$$OR = \frac{|\text{Surfaced Findings} \cap \text{Acted Items}|}{|\text{Acted Items}|}$$
Where an item is considered "Acted" if at least one verified maintainer action occurred during $[T_0, T_0 + \Delta t]$.

### 9.2 Primary Metric: Top-5 Outcome Hit Rate ($T_5^O$)
Measures what proportion of the tool's top 5 highest-priority recommendations received subsequent maintainer action:
$$T_5^O = \frac{|\text{Top 5 Findings} \cap \text{Acted Items}|}{\min(5, \; |\text{Acted Items}|)}$$

### 9.3 Ranking Metric: Mean Reciprocal Rank of First Action ($MRR_A$)
Measures how high in the brief the first acted-upon item appears:
$$MRR_A = \frac{1}{\text{Rank of first surfaced item that received maintainer action}}$$

### 9.4 Diagnostic Audit: Surfaced Inaction Breakdown
For findings surfaced in the brief that received *no* maintainer action during the window, an independent qualitative audit classifies them into:
1. **Category A (Backlog Starvation / Genuine Blindspot):** Legitimate, high-impact bugs or valid PRs that maintainers overlooked due to bandwidth limits.
2. **Category B (False Alarm / Trivial):** Minor, invalid, or noisy items that did not warrant maintainer attention.

---

## 10. Role of the Synthetic Benchmark

The existing synthetic benchmark (Days 2–3) and its artifacts (`golden_ground_truth.json`, `score_evaluator.py`, `tests/test_s2_runner.py`) are **retained and repurposed as an Engineering Regression Test Suite**.
- **Purpose:** Verifies that system modifications do not break input parsing, JSON serialization, citation link generation, or deterministic triage rules.
- **Boundary:** The synthetic suite serves strictly as a mechanical CI test. It does not determine the scientific feasibility or production go/no-go decision.

---

## 11. Conclusion & Recommendations

1. **Adopt Observable Maintainer Outcomes as Empirical Target:** Replace synthetic rule-based labels with verified maintainer action events from GitHub's Timeline API.
2. **Execute Dual-Track Outcome Evaluation:**
   - **Track 1 (Historical Replay Slices):** Replay high-velocity historical windows to obtain statistical power ($N \ge 25$ actions).
   - **Track 2 (Prospective Forward Test):** Evaluate on the November 24 $\rightarrow$ December 8, 2026 window for uncontaminated forward validation.
3. **Ratify Protocol Amendment 3:** Pre-register the outcome-based metrics, maintainer identity heuristics, and decoupled decision framework before writing S4 prototype code.
