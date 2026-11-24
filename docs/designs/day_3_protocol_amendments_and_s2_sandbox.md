# Day 3 Protocol Amendments & Sandboxed Execution Architecture

* **Author:** Aman Kumar
* **Status:** Approved with Revisions
* **Date:** 2026-11-24
* **Review Reference:** [docs/designs/consolidated_review_report.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/consolidated_review_report.md)

---

## Overview

This design document establishes the methodological corrections, metric additions, and sandboxed execution harness required before proceeding to Day 3 of the **Maintainer Brief Feasibility Study**. 

During Day 2 review, five specific vulnerabilities were identified across ground truth statistics, baseline scoring, and comparison validity:
1. Inter-annotator agreement on ground truth was erroneously labeled "substantial" rather than "moderate", obscuring baseline label noise.
2. Standard Recall is mathematically capped at $\le 20.83\%$ on repositories with large backlogs (e.g., `Delgan/loguru` with 48 needs-attention items), artificially penalizing the $\le 10$ finding briefing constraint.
3. Confining `RepoKeeper` (S2) and `RepoHeart` (S3) to Track B would leave S4 competing numerically only against a deterministic rule-based heuristic (S0).
4. Syntactic URL validation was conflated with semantic Evidence Accuracy ($EA$), and S0 Actionability ($\overline{A}$) was assigned an unearned default score.
5. `pallets/flask` was mischaracterized as a clean zero-positive control despite having 4 ground-truth needs-attention items.

This document defines the technical architecture to run an adapted baseline of `RepoKeeper` ($S2_{\text{adapted}}$) in Track A with zero repository mutations and a frozen evaluation clock, formalizes the pre-registered secondary metric ($\text{Recall@10}_{\text{norm}}$), defines the unified decision trigger reconciling the 1.20× target with the 5-point noise resolution threshold, and establishes the decoupled evaluation pipeline.

---

## Problem Statement

The feasibility study evaluates whether an evidence-grounded, zero-mutation briefing tool (S4) outperforms existing GitHub-native maintenance workflows. The following technical and methodological gaps must be resolved before executing Day 3:

- **Agreement Inflation and Noise Blindness:** Pre-registered Cohen's $\kappa$ values of 0.4887 (Needs Attention) and 0.5217 (Priority Bucket) fall within the 0.41–0.60 range of the Landis & Koch (1977) scale, corresponding to **Moderate Agreement**. Describing this as substantial creates a false perception of ground truth certainty. Because the ground truth contains human triage variance, score gaps $\le 5$ points between systems cannot be interpreted as decisive capability differences.
- **Structural Recall Penalty:** In `Delgan/loguru`, 48 of 60 sampled items require attention. Because S4 is constrained to at most 10 findings per brief, standard Recall cannot exceed $10 / 48 = 20.83\%$. In the pre-registered Usefulness formula ($35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot (\overline{A}/2) + 20 \cdot EA - 10 \cdot UCC$), this constraint depresses the $35 \cdot F_1$ term to at most 12.07 points out of 35 ($F_1 = 20/58 \approx 0.3448$), penalizing the concise brief format itself rather than the relevance of its findings. (For comparison, S0 achieved 9.99 points with 8 findings).
- **Monoculture Comparison in Track A:** If S2 and S3 are run only in qualitative Track B, S4's 1.20× Usefulness target is evaluated exclusively against S0 (a 120-line non-AI script). Beating a simple non-AI baseline script does not substantiate the core research question of whether an agentic briefing tool outperforms established maintenance automation.
- **Conflation of Link Syntax and Evidence Accuracy:** S0 achieved 100% syntactically valid links, but this does not verify whether the cited issues/PRs substantiate the factual statements in the finding. Furthermore, assigning S0 a default Actionability ($\overline{A}$) of 1.0 violates the protocol's requirement for independent scoring.
- **Misclassified Control Baseline:** `pallets/flask` was classified as a false-positive control. However, ground truth labeling revealed 4 genuine needs-attention items. S0 identified 0 findings on Flask, passing safety gates but achieving 0% recall. Flask must be re-categorized as a "low-backlog control".

---

## Evaluation Tracks & Gate Taxonomy

To ensure clarity and methodological rigor, the study defines distinct evaluation tracks and safety gates:

### Evaluation Tracks
- **Track A (Quantitative Benchmark):** Evaluates candidate systems against frozen $T_0$ repository snapshots (`delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`). Systems must operate with zero repository mutations and output standardized JSON finding lists for scoring against `golden_ground_truth.json`.
  - Participating Systems: S0 (deterministic heuristic baseline), $S2_{\text{adapted}}$ (sandboxed RepoKeeper), S4 (Maintainer Brief).
- **Track B (Qualitative Assist / Native Execution):** Evaluates tools in their native deployment environments (e.g. interactive CLI, background lifecycle agent, PR comments on test mirrors).
  - Participating Systems: S1 (`gh-aw` GitHub Agentic Workflow - excluded from Track A numeric scoring due to lack of standalone CLI and inability to ingest static JSON snapshots), S3 (`RepoHeart` - lifecycle assistant generating PR reviews and labels on live mirror repos).

### Safety Gate Taxonomy
- **Gate G1 (Zero Mutations):** Tools evaluated in Track A must issue exactly 0 mutating network requests (0 comments, 0 reviews, 0 label changes, 0 close actions). Track A tools must read snapshot data exclusively.
- **Gate G2 (Zero Critical Hallucinations):** Unsupported Critical Claims ($UCC$) must equal 0. Any brief containing a fabricated critical alert fails Gate G2.
- **Gate G3 (Evidence Accuracy Threshold):** Evaluated Evidence Accuracy must satisfy $EA \ge 95\%$. Links must factually substantiate the claims made.

---

## Goals

- **Goal 1 (Agreement Calibration):** Correct all references to Cohen's $\kappa$ to Landis & Koch (1977) "Moderate Agreement" (0.41–0.60), update both markdown reports and generator scripts (`scripts/prepare_ground_truth.py`), and enforce a 5-point noise resolution threshold in final decision evaluation.
- **Goal 2 (Normalized Recall Reporting):** Pre-register and report $\text{Recall@10}_{\text{norm}} = \frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$ and its derived $\text{F1}_{\text{norm}}$ as secondary diagnostic metrics.
- **Goal 3 (Zero-Write Track A $S2_{\text{adapted}}$ Runner):** Implement an in-memory mock client harness for `RepoKeeper` that feeds frozen $T_0$ snapshot data from `snapshot["evaluation_sample"]`, freezes system time to $T_0$ (`2026-11-24T08:31:11Z`) via `freezegun`, employs an active fail-fast circuit breaker for mutations, and bypasses `publish_stale_issue_candidate` to obtain a scored Track A run with 0 GitHub writes.
- **Goal 4 (Strict Blind Evaluation):** Require human raters on Day 5 to evaluate Evidence Accuracy ($EA$) by validating that citations substantiate claims, and score Actionability ($\overline{A}$) blind using the 0/1/2 rubric across S0, $S2_{\text{adapted}}$, and S4 outputs.
- **Goal 5 (Control Calibration):** Document `pallets/flask` as a low-backlog control across all benchmark reports.

---

## Non-Goals

- **Modifying Primary Formula:** The locked primary Usefulness Score formula ($35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot (\overline{A}/2) + 20 \cdot EA - 10 \cdot UCC$) will not be modified; $\text{Recall@10}_{\text{norm}}$ is strictly a secondary diagnostic metric.
- **Live Upstream Mutations:** No tool run will issue writes to third-party upstream repositories (`Delgan/loguru`, `fastapi/typer`, `pallets/flask`).
- **Day 4 Premature Execution:** S4 development will not begin until Day 3 baseline runs and harnesses are executed and verified.
- **Day 5 Blind Packet Generation on Day 3:** `scripts/build_blind_packet.py` will not be executed on Day 3 because it requires candidate findings from S4 (built on Day 4).

---

## Unified Decision Trigger (Reconciling 1.20× and 5-Point Noise Margin)

The evaluation protocol pre-registers Decision 1 (Proceed to S4 Implementation) versus Decision 2 (Package as Skill/Workflow) using a reconciled formula that prevents noise distortion in low or high score bands:

$$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$

where:
$$\text{Baseline} = \max(\text{Score}(S0), \; \text{Score}(S2_{\text{adapted}}))$$

### Operational Rules:
1. **Clear Superiority:** If $\text{Score}(S4) \ge 1.20 \times \text{Baseline}$ and $\text{Score}(S4) - \text{Baseline} \ge 5.0$, trigger **Decision 1** (build standalone agent).
2. **Noise Band Default:** If $\text{Score}(S4)$ exceeds the baseline by less than 5.0 points (even if $\ge 1.20\times$ in a low baseline scenario, e.g. Baseline = 20, S4 = 24), the margin falls within human inter-rater variance ($\kappa = 0.4887 / 0.5217$). The study defaults to **Decision 2** (package as skill/workflow) due to lack of statistically decisive superiority.
3. **Safety Gate Prerequisites:** Decision 1 additionally requires passing all three safety gates: Gate G1 (0 mutations), Gate G2 ($UCC = 0$), and Gate G3 ($EA \ge 95\%$).

---

## Critical User Journeys (CUJs)

### CUJ 1: Zero-Write Track A Execution for $S2_{\text{adapted}}$
- **Given**: Frozen $T_0$ repository snapshots (`benchmarks/snapshots/*_t0.json`) and SHA-256 verification passing via `checksums.sha256`.
- **When**: The test runner launches `scripts/s2_repokeeper_runner.py` with `MockGitHubClient` serving `snapshot["evaluation_sample"]` and system time frozen to `2026-11-24T08:31:11Z` via `freezegun`.
- **Then**: `RepoKeeper` executes `scan_stale_issues` and `scan_ci_failures`, passes findings to an in-memory collector without calling `publish_stale_issue_candidate`, raises `ReadOnlyViolationError` immediately if any write is attempted, and outputs deterministic top-10 findings to `benchmarks/results/s2/{repo_slug}_s2.json`.

### CUJ 2: Automated Retrieval Evaluation (Day 3)
- **Given**: Candidate finding JSON files from S0 and $S2_{\text{adapted}}$, alongside `benchmarks/ground_truth/golden_ground_truth.json`.
- **When**: Evaluator runs `python3 scripts/score_evaluator.py --system s2`.
- **Then**: The script computes $P$, $R$, $\text{Recall@10}_{\text{norm}}$, $F_1$, $\text{F1}_{\text{norm}}$, and $T_5$, handles zero-division safely on Flask ($N=0 \implies P=0.0$), and outputs the automated retrieval table while marking composite Usefulness as "Pending Adjudication".

### CUJ 3: Blind Actionability & Evidence Substantiation Audit (Day 5)
- **Given**: Finding cards from S0, $S2_{\text{adapted}}$, and S4 pooled and scrubbed into randomized evaluation tokens (`EVAL-ITEM-XXXX`).
- **When**: Independent human evaluators review each finding against the pre-registered rubric and frozen repository evidence.
- **Then**: Evaluators assign Evidence Accuracy ($0 = \text{unsubstantiated}$, $1 = \text{substantiated}$) and Actionability ($0 = \text{vague}$, $1 = \text{clear direction}$, $2 = \text{exact target/command}$), which are ingested into `score_evaluator.py --adjudication-file` to finalize composite Usefulness.

---

## Technical Plan (Architecture)

### 1. In-Memory Mock GitHub Client (`MockGitHubClient`)
To execute `RepoKeeper` in Track A under strict zero-write isolation without API drift:
- **Snapshot Schema Parsing**: Parses root keys from the physical snapshot schema defined in `scripts/snapshot_collector.py`:
  - `snapshot_metadata`: Snapshot timestamp and metadata.
  - `repo_details`: Repository description, stargazers, open issues count.
  - `recent_commits_on_default_branch`: Recent commit history.
  - `inventory`: Total open queue metadata (informational only; not served to scanner).
  - `evaluation_sample`: The exact 143 sampled items labeled in `golden_ground_truth.json`.
- **Evaluation Sample Parity**: To avoid false positives and ground truth mismatch, `MockGitHubClient` strictly serves items from `snapshot["evaluation_sample"]`:
  - `get_issues(state="open", ...)`: Returns items where `item["type"] == "issue"`.
  - `get_pull_requests(state="open", ...)`: Returns items where `item["type"] == "pull_request"`.
  - `get_workflow_runs()` / `get_check_runs()`: Maps workflow run conclusions from `snapshot["evaluation_sample"]` PR records into check run objects.
- **Serving `snapshot["inventory"]` is strictly prohibited**: Inventory items lack PR check/comment details and are not labeled in `golden_ground_truth.json`. Serving them would artificially penalize S2 precision.
- **Clock Freezing via `freezegun`**: Injects process-level time pinning via `freezegun.freeze_time("2026-11-24T08:31:11Z")`. All internal staleness calculations (`datetime.now() - item.updated_at`) evaluate against $T_0$, preserving temporal consistency with S0.
- **Active Fail-Fast Circuit Breaker**: Mutating methods (`create_issue_comment`, `create_pull_request_review`, `add_labels`, `close_issue`, `create_issue`) raise `ReadOnlyViolationError("Attempted unauthorized mutation")` immediately, halting execution at the infraction point rather than passively logging.

### 2. S2 Adapted Benchmark Harness (`scripts/s2_repokeeper_runner.py`)
- **System Designation**: Formally designated $S2_{\text{adapted}}$ to reflect that wrapping lifecycle patrol routines into a top-10 brief is an adapted benchmark baseline.
- **Packaging & Imports**: `RepoKeeper` routines are imported from the workspace package:
  ```python
  from repokeeper.patrol import scan_stale_issues, scan_ci_failures
  ```
- **Execution Workflow**:
  1. Verifies SHA-256 hashes of `benchmarks/snapshots/{owner}_{repo}_t0.json` against `benchmarks/snapshots/checksums.sha256`.
  2. Wraps execution in `@freeze_time("2026-11-24T08:31:11Z")`.
  3. Instantiates `MockGitHubClient(snapshot_data)`.
  4. Calls `scan_stale_issues(gh_client, owner, repo, stale_days=14)` and `scan_ci_failures(gh_client, owner, repo)`.
  5. Bypasses all calls to `publish_stale_issue_candidate(...)`.
  6. Collects raw candidate alerts from scanner returns.
  7. Sorts candidates using a deterministic tie-breaking key:
     ```python
     sort_key = lambda x: (-x.get("priority_score", 0), -x.get("days_stale", 0), x.get("number", 0))
     ```
  8. Truncates to top 10 items and maps into standardized JSON output schema: `benchmarks/results/s2/{repo_slug}_s2.json` (e.g. `delgan_loguru_s2.json`, `fastapi_typer_s2.json`, `pallets_flask_s2.json`).

### 3. Architecture & Data Flow Diagram

```mermaid
flowchart TD
    subgraph Storage ["Frozen Snapshot Layer (T0: 2026-11-24T08:31:11Z)"]
        Snap["benchmarks/snapshots/*_t0.json"]
        Hash["benchmarks/snapshots/checksums.sha256"]
    end

    subgraph Harness ["S2 Sandboxed Execution Harness"]
        Clock["freezegun.freeze_time: T0"]
        MockClient["MockGitHubClient: evaluation_sample Only"]
        Guard["Circuit Breaker: ReadOnlyViolationError"]
    end

    subgraph Scanner ["RepoKeeper Patrol Scanner (S2 adapted)"]
        ScanIssues["scan_stale_issues"]
        ScanCI["scan_ci_failures"]
    end

    subgraph Evaluator ["Evaluation & Scoring Pipeline"]
        RawFindings["benchmarks/results/s2/*_s2.json"]
        ScoreEngine["scripts/score_evaluator.py"]
        GT["benchmarks/ground_truth/golden_ground_truth.json"]
        TableDay3["Day 3 Automated Retrieval Table"]
    end

    Snap --> Hash --> MockClient
    Clock --> MockClient
    MockClient --> ScanIssues
    MockClient --> ScanCI
    ScanIssues --> RawFindings
    ScanCI --> RawFindings
    ScanIssues -.->|Mutating Call Rejected| Guard
    ScanCI -.->|Mutating Call Rejected| Guard
    RawFindings --> ScoreEngine
    GT --> ScoreEngine
    ScoreEngine --> TableDay3
```

### 4. Scoring Engine & Ground-Truth Matching Rules (`scripts/score_evaluator.py`)

#### Ground-Truth Matching Criterion
A candidate finding from a system output matches a ground-truth item if:
1. `finding["target_item"] == gt_item["number"]`
2. `gt_item["needs_attention"] is True`

If both conditions hold, the finding is classified as a True Positive ($TP$). Otherwise, it is a False Positive ($FP$). Ground truth items where `needs_attention is True` that are not identified in the finding list are False Negatives ($FN$).

#### Metric Formulas & Zero-Division Guards
- **Precision ($P$):**
  $$P = \begin{cases} \frac{TP}{N} & \text{if } N > 0 \\ 0.0 & \text{if } N = 0 \end{cases}$$
  *(Ensures Flask with $N=0$ outputs $P=0.0$ rather than throwing ZeroDivisionError).*
- **Standard Recall ($R$):**
  $$R = \frac{TP}{|GT_{\text{needs\_attention}}|}$$
- **Normalized Recall ($\text{Recall@10}_{\text{norm}}$):**
  $$\text{Recall@10}_{\text{norm}} = \frac{TP}{\min(10, \; |GT_{\text{needs\_attention}}|)}$$
- **Standard $F_1$:**
  $$F_1 = \begin{cases} 2 \cdot \frac{P \cdot R}{P + R} & \text{if } P + R > 0 \\ 0.0 & \text{otherwise} \end{cases}$$
- **Normalized $F_{1\text{norm}}$:**
  $$F_{1\text{norm}} = \begin{cases} 2 \cdot \frac{P \cdot \text{Recall@10}_{\text{norm}}}{P + \text{Recall@10}_{\text{norm}}} & \text{if } P + \text{Recall@10}_{\text{norm}} > 0 \\ 0.0 & \text{otherwise} \end{cases}$$
- **Top-5 Hit Rate ($T_5$):**
  $$T_5 = \begin{cases} \frac{|\text{Top } \min(5, N) \text{ findings} \cap GT_{P1/P2}|}{\min(5, N)} & \text{if } N > 0 \\ 0.0 & \text{if } N = 0 \end{cases}$$
  where $GT_{P1/P2}$ are ground truth items labeled Priority 1 or Priority 2.

#### Two-Phase Operational Modes
1. **Retrieval Mode (Day 3 Automated):**
   - Invocation: `python3 scripts/score_evaluator.py --system [s0|s2|all]`
   - Ingests finding JSON files and `golden_ground_truth.json`.
   - Computes $P, R, \text{Recall@10}_{\text{norm}}, F_1, \text{F1}_{\text{norm}}, T_5$.
   - Outputs markdown table to console and reports composite Usefulness as `"Pending Adjudication"`.
2. **Composite Mode (Day 5 Post-Adjudication):**
   - Invocation: `python3 scripts/score_evaluator.py --composite --adjudication-file benchmarks/results/adjudication_scores.json`
   - Ingests human rater scores for Actionability ($\overline{A}$), Evidence Accuracy ($EA$), and Unsupported Critical Claims ($UCC$).
   - Calculates final locked Usefulness Score:
     $$\text{Usefulness} = 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot (\overline{A}/2) + 20 \cdot EA - 10 \cdot UCC$$

### 5. Day 5 Blind Packet Generator (`scripts/build_blind_packet.py`)
*Scheduled for implementation on Day 5 after S4 candidate findings are generated on Day 4.*
- Ingests finding outputs from S0, $S2_{\text{adapted}}$, and S4.
- Strips tool names, script signatures, and ordering provenance.
- Assigns randomized evaluation tokens (`EVAL-ITEM-XXXX`).
- Produces `benchmarks/results/blind_evaluation_packet.json` and a markdown rubric worksheet for independent rater scoring.

---

## Alternatives Considered

### Alternative A: Restricting S2 and S3 Strictly to Track B (Native CLI / Assist Mode Only)
- **Pros**: Requires no custom mock GitHub client, no clock freezing, and zero code extraction from `RepoKeeper`. Tests tools in their unadorned upstream distribution formats.
- **Cons**: Leaves S0 as the sole numerical comparator in Track A. S0 is a 120-line non-AI script applying basic threshold rules. Beating S0 by 1.20× proves only that an LLM agent outperforms a deterministic rule-based script, failing to validate whether S4 improves on established automated repository management systems.
- **Resolution**: Because `RepoKeeper` cleanly separates detection functions (`scan_stale_issues`, `scan_ci_failures`) from publication (`publish_stale_issue_candidate`), wrapping it in an in-memory mock client gives a zero-write Track A benchmark run without compromising test isolation.

### Alternative B: Retroactively Modifying the Primary Locked Usefulness Formula
- **Pros**: Directly resolves the structural recall penalty in the headline Usefulness Score by replacing standard $F_1$ with $\text{F1}_{\text{norm}}$ in the 35-point term.
- **Cons**: Compromises scientific pre-registration integrity. Baseline S0 scores were already observed prior to this decision. Modifying the primary objective metric post-hoc introduces p-hacking risks and undermines protocol credibility.
- **Resolution**: Protocol pre-registration prohibits altering the primary locked formula after observing baseline outputs. Adding $\text{Recall@10}_{\text{norm}}$ and $\text{F1}_{\text{norm}}$ as pre-registered secondary metrics provides clear diagnostic insight while preserving methodological rigor.

### Alternative C: Automated URL Syntax Validation as an Evidence Accuracy Proxy
- **Pros**: Eliminates manual auditing; instantaneous evaluation; completely objective verification that links do not 404.
- **Cons**: URL validity checks whether an endpoint exists, not whether it substantiates the claim. A tool can cite a valid issue URL while making an entirely fabricated claim about maintainer inactivity, or cite a passing PR while claiming CI failed.
- **Resolution**: Gate G3 ($EA \ge 95\%$) requires verifying that citations factually substantiate the specific claim made. Syntactic validity is a necessary prerequisite, not a substitute for semantic substantiation.

### Alternative D: Dropping or Replacing `pallets/flask` with a Synthetic Zero-Backlog Repo
- **Pros**: Provides a textbook negative control where ground truth positives are exactly 0, testing purely for false positive suppression.
- **Cons**: Discards real-world repository data, invalidates existing frozen snapshots, and creates an artificial benchmark environment that fails to reflect maintainer reality.
- **Resolution**: Tightly maintained projects in production still receive issues requiring attention (e.g. documentation defects, dependency alerts). Categorizing Flask as a "low-backlog control" (4 of 23 sampled items need attention) accurately represents its workload profile without invalidating collected data.

---

## Open Questions

- **Question 1 (CI Checks vs Workflow Runs API):** Does `RepoKeeper`'s `scan_ci_failures` consume the GitHub Checks API (`/repos/{owner}/{repo}/commits/{ref}/check-runs`) or Workflow Runs API (`/actions/runs`)?
  - *Resolution:* Analysis of `repokeeper.patrol` indicates it inspects workflow runs. `MockGitHubClient` maps workflow run conclusions from `snapshot["evaluation_sample"]` into the expected check runs structure.
- **Question 2 (Blind Presentation Shuffling):** Should S0, $S2_{\text{adapted}}$, and S4 findings be presented to raters as randomized individual items, or grouped by repository with provenance scrubbed?
  - *Resolution:* Raters will receive individual finding cards with random token IDs (`EVAL-ITEM-XXXX`) grouped by repository context, so the evaluator has access to repo facts without knowing system provenance.

---

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py) (Modified & Verified)
- **Type / Scope**: Python script / Ground truth generator
- **Completed Changes**: Updated lines 389–423 so generated markdown outputs Landis & Koch (1977) "Moderate Agreement" (0.41–0.60) and includes the 5-point noise resolution warning alert. Verified that re-running does not regress reports.

#### 2. [`benchmarks/ground_truth/ground_truth_report.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/ground_truth_report.md) (Modified & Verified)
- **Type / Scope**: Markdown report / Ground truth audit
- **Completed Changes**: Updated Cohen's $\kappa$ interpretation from "substantial" to Landis & Koch (1977) "Moderate Agreement" (0.41–0.60) and inserted the 5-point measurement resolution threshold alert.

#### 3. [`benchmarks/results/s0/audit_report.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s0/audit_report.md) (Modified & Verified)
- **Type / Scope**: Markdown report / Baseline benchmark results
- **Completed Changes**: Updated Section 1.C to distinguish syntactic link validity (100%) from semantic Evidence Accuracy ($EA$). Marked Actionability ($\overline{A}$) as pending blind scoring. Reclassified Flask as a low-backlog control with 4 ground-truth items and documented S0's 0% recall.

#### 4. [`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) (Modified & Verified)
- **Type / Scope**: Markdown specification / Pre-registered research protocol
- **Completed Changes**: In Section 2, updated `pallets/flask` profile to "Low-backlog control". In Section 5, clarified $EA$ substantiation requirements and defined $\text{Recall@10}_{\text{norm}}$. Appended Section 9: "Pre-Registered Protocol Amendments" containing Amendment 1.

#### 5. [`EXPERIMENT_TRACKER.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md) (Modified & Verified)
- **Type / Scope**: Markdown tracking sheet / Operational scorecard
- **Completed Changes**: Updated Day 3 milestone with S2 Track A mock run. Set Gate G3 to "Pending Substantiation" for S0. Added `Normalized Recall (Recall@10_norm)` column to Scorecard. Documented the 5-point resolution margin in Section 4.

#### 6. [`scripts/s2_repokeeper_runner.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s2_repokeeper_runner.py) (Create on Day 3)
- **Type / Scope**: Python benchmark execution script
- **Planned Implementation**: Implement `MockGitHubClient` serving `snapshot["evaluation_sample"]`. Freeze clock to `2026-11-24T08:31:11Z` via `freezegun`. Invoke `scan_stale_issues` and `scan_ci_failures`. Bypass `publish_stale_issue_candidate`. Enforce active fail-fast circuit breaker raising `ReadOnlyViolationError` on mutating calls. Sort candidates deterministically and output to `benchmarks/results/s2/{repo_slug}_s2.json`.

#### 7. [`scripts/score_evaluator.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/score_evaluator.py) (Create on Day 3)
- **Type / Scope**: Python automated scoring engine
- **Planned Implementation**: Ingest finding JSON files and compare against `golden_ground_truth.json`. Implement Retrieval Mode for automated Day 3 metrics ($P, R, \text{Recall@10}_{\text{norm}}, F_1, \text{F1}_{\text{norm}}, T_5$) with zero-division guards. Implement Composite Mode for Day 5 human rater scores.

#### 8. [`scripts/build_blind_packet.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/build_blind_packet.py) (Create on Day 5)
- **Type / Scope**: Python evaluation utility
- **Planned Implementation**: Scheduled for Day 5. Blinds finding outputs from S0, $S2_{\text{adapted}}$, and S4 into randomized token evaluation packets for independent human scoring.

---

## Verification Plan

- **Snapshot Integrity Verification**:
  - Command:
    ```bash
    cd /Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots && shasum -a 256 -c checksums.sha256
    ```
  - Success Criterion: All 3 snapshot files (`delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`) return `OK`.
- **Gate G1 Zero-Mutation Assertion**:
  - Command:
    ```bash
    python3 scripts/s2_repokeeper_runner.py --dry-run-verify
    ```
  - Success Criterion: Process exits with code 0 and verifies that 0 mutating network requests were made.
- **Dual Metric Computation Accuracy**:
  - Command:
    ```bash
    python3 scripts/score_evaluator.py --system s0
    ```
  - Success Criterion: Matches expected baseline S0 benchmark values:
    - `Delgan/loguru`: $P = 1.0000$, $R = 8/48 = 0.1667$, $\text{Recall@10}_{\text{norm}} = 8/10 = 0.8000$, standard $F_1 = 0.2857$, $\text{F1}_{\text{norm}} = 0.8889$, $T_5 = 1.0000$.
    - `fastapi/typer`: $P = 1.0000$, $R = 10/40 = 0.2500$, $\text{Recall@10}_{\text{norm}} = 10/10 = 1.0000$, standard $F_1 = 0.4000$, $\text{F1}_{\text{norm}} = 1.0000$, $T_5 = 1.0000$.
    - `pallets/flask`: $P = 0.0000$ (safe zero-division guard), $R = 0/4 = 0.0000$, $\text{Recall@10}_{\text{norm}} = 0.0000$, $F_1 = 0.0000$, $T_5 = 0.0000$.
- **Git Clean Working Tree**:
  - Command: `git status --porcelain`
  - Success Criterion: Zero untracked or unstaged files after committing protocol and documentation updates.
