# Day 3 Implementation Plan: S2 & S3 Sandboxed Benchmark Harness, Dual-Metric Scoring Engine & Track B Audit

* **Author:** Aman Kumar
* **Date:** 2026-11-24
* **Design Reference:** [docs/designs/day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Status:** Ready for Execution
* **Branch Target:** `main` (in `/Users/amankumar/Aman/Agents/repo-lighthouse`)

---

## 1. Executive Summary & Objectives

This implementation plan specifies the exact step-by-step technical procedures to execute Day 3 of the **Maintainer Brief Feasibility Study** in strict adherence to the pre-registered protocol [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) and its approved design revisions [docs/designs/day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md).

### Day 3 Objectives:
1. **$S2_{\text{adapted}}$ Package & Runner:** Implement the adapted `repokeeper.patrol` scanner and the zero-mutation in-memory benchmark harness (`scripts/s2_repokeeper_runner.py`) utilizing `freezegun` time pinning to $T_0$ (`2026-11-24T08:31:11Z`), strict `evaluation_sample` isolation, and an active fail-fast circuit breaker (`ReadOnlyViolationError`).
2. **Dual-Metric Automated Scoring Engine:** Implement `scripts/score_evaluator.py` supporting Day 3 Retrieval Mode ($P$, $R$, $\text{Recall@10}_{\text{norm}}$, $F_1$, $\text{F1}_{\text{norm}}$, $T_5$) with zero-division safety on low-backlog controls, and Day 5 Composite Mode for human qualitative scores ($\overline{A}$, $EA$, $UCC$).
3. **Automated Test Suite:** Provide `tests/test_s2_runner.py` and `tests/test_score_evaluator.py` verifying snapshot parity, gate assertions, and scoring accuracy under `pytest`.
4. **Benchmark Execution across Repositories:** Run S0 and $S2_{\text{adapted}}$ across all three study repositories (`Delgan/loguru`, `fastapi/typer`, `pallets/flask`), generating standardized result JSONs in `benchmarks/results/s2/`.
5. **Track B Qualitative Assessment & Blocker Logging:** Complete the qualitative native trial audit for S2 (`RepoKeeper`) CLI dry-run and S3 (`RepoHeart`) mirror logs in `benchmarks/research/s2_s3_track_b_audit.md`.
6. **Operational Sync:** Update `EXPERIMENT_TRACKER.md`, `benchmarks/results/s2/audit_report.md`, `CHANGELOG.md`, and `GITLOG.md`.

---

## 2. Architecture & Component Blueprint

```mermaid
flowchart TD
    subgraph S2_Sandbox ["S2 Sandboxed Harness (Track A)"]
        Snap["benchmarks/snapshots/*_t0.json"]
        Check["benchmarks/snapshots/checksums.sha256"]
        MockClient["MockGitHubClient (evaluation_sample Only)"]
        Guard["Circuit Breaker: ReadOnlyViolationError"]
        Freeze["freezegun.freeze_time: 2026-11-24T08:31:11Z"]
        Patrol["src/repokeeper/patrol.py (scan_stale_issues, scan_ci_failures)"]
        Sort["Deterministic Sort: (-priority_score, -days_stale, number)"]
        S2_JSON["benchmarks/results/s2/{repo_slug}_s2.json"]
    end

    subgraph Scoring ["Scoring Engine (scripts/score_evaluator.py)"]
        S0_JSON["benchmarks/results/s0/{repo_slug}_s0.json"]
        GT["benchmarks/ground_truth/golden_ground_truth.json"]
        Evaluator["score_evaluator.py (Retrieval Mode)"]
        Scorecard["EXPERIMENT_TRACKER.md Scorecard Table"]
    end

    subgraph Track_B ["Qualitative Baseline Audit (Track B)"]
        S2_CLI["repokeeper doctor / dry-run inspection"]
        S3_Log["RepoHeart mirror write audit"]
        AuditDoc["benchmarks/research/s2_s3_track_b_audit.md"]
    end

    Snap --> Check --> MockClient
    Freeze --> Patrol
    MockClient --> Patrol
    Patrol -.->|Mutation Call| Guard
    Patrol --> Sort --> S2_JSON
    S0_JSON --> Evaluator
    S2_JSON --> Evaluator
    GT --> Evaluator
    Evaluator --> Scorecard
    S2_CLI --> AuditDoc
    S3_Log --> AuditDoc
```

---

## 3. Target Files & Codebase Modifications

| File Path | Operation | Component Role |
| :--- | :---: | :--- |
| `src/repokeeper/__init__.py` | Create | Package initialization for adapted `repokeeper` baseline. |
| `src/repokeeper/patrol.py` | Create | Detection routines: `scan_stale_issues`, `scan_ci_failures`, and uncalled `publish_stale_issue_candidate`. |
| `scripts/s2_repokeeper_runner.py` | Create | In-memory `MockGitHubClient`, SHA-256 validation, deterministic sorting, and top-10 JSON generation. |
| `scripts/score_evaluator.py` | Create | Dual-metric computation engine ($P$, $R$, $\text{Recall@10}_{\text{norm}}$, $F_1$, $\text{F1}_{\text{norm}}$, $T_5$) with zero-division handling. |
| `tests/test_s2_runner.py` | Create | Unit tests verifying `MockGitHubClient`, clock freezing, circuit breaker, and deterministic ranking. |
| `tests/test_score_evaluator.py` | Create | Unit tests verifying ground truth matching, zero-division on Flask, and dual-metric arithmetic. |
| `benchmarks/results/s2/delgan_loguru_s2.json` | Generate | Standardized top-10 findings for `Delgan/loguru`. |
| `benchmarks/results/s2/fastapi_typer_s2.json` | Generate | Standardized top-10 findings for `fastapi/typer`. |
| `benchmarks/results/s2/pallets_flask_s2.json` | Generate | Standardized findings for `pallets/flask` (low-backlog control). |
| `benchmarks/results/s2/execution_metadata.json` | Generate | Execution metadata, checksums, and environment details for S2 runs. |
| `benchmarks/results/s2/audit_report.md` | Generate | Comprehensive audit report for $S2_{\text{adapted}}$ baseline execution. |
| `benchmarks/research/s2_s3_track_b_audit.md` | Create | Qualitative assessment and blocker logging for S2 CLI and S3 mirror runs. |
| `EXPERIMENT_TRACKER.md` | Modify | Update Day 3 status, Gate Tracker, and populate automated retrieval scores. |
| `CHANGELOG.md` | Modify | Record Day 3 milestone completion. |
| `GITLOG.md` | Modify | Log Day 3 implementation commit details. |

---

## 4. Detailed Step-by-Step Execution Plan

### Step 1: Package Scaffolding & Adapted `repokeeper.patrol` Implementation

#### 1.1 Create `src/repokeeper/__init__.py`
Establish `src/repokeeper` as a Python package exposing the baseline version string:
```python
"""RepoKeeper Adapted Baseline Package (S2_adapted)."""
__version__ = "0.1.0-adapted"
```

#### 1.2 Implement `src/repokeeper/patrol.py`
Implement the adapted patrol detection routines without internal network calls:
- **`scan_stale_issues(gh_client, owner: str, repo: str, stale_days: int = 14) -> List[Dict[str, Any]]`**:
  - Ingests issues from `gh_client.get_issues(owner, repo, state="open")`.
  - Determines staleness relative to the current evaluation time ($T_0$): `days_idle = max(0, (now - updated_at).days)`.
  - Flags issues where `days_idle >= stale_days`.
  - Computes candidate priority score: base score $50 + \min(50, \text{days\_idle}) + (20 \text{ if bug in labels else } 0)$.
  - Returns candidate alert records containing `number`, `title`, `type` ("issue"), `url`, `days_stale`, `priority_score`, `category` ("stale_issue"), `recommended_action`.
- **`scan_ci_failures(gh_client, owner: str, repo: str) -> List[Dict[str, Any]]`**:
  - Ingests pull requests from `gh_client.get_pull_requests(owner, repo, state="open")`.
  - Queries `gh_client.get_check_runs(owner, repo, pr["head_sha"])` or inspects `pr.get("pr_checks", [])`.
  - Identifies non-success terminal statuses: `["failure", "timed_out", "action_required", "startup_failure", "cancelled"]`.
  - Computes candidate priority score: base score $90 + \min(10, \text{failing\_check\_count} \times 2)$.
  - Returns candidate alert records containing `number`, `title`, `type` ("pull_request"), `url`, `days_stale`, `priority_score`, `category` ("failing_ci"), `recommended_action`.
- **`publish_stale_issue_candidate(gh_client, candidate: Dict[str, Any]) -> None`**:
  - Uninvoked stub simulating publication. If invoked, attempts to call `gh_client.create_issue_comment(...)` which triggers the circuit breaker.

---

### Step 2: In-Memory Mock GitHub Client & Benchmark Runner (`scripts/s2_repokeeper_runner.py`)

#### 2.1 Implement `MockGitHubClient`
- **Root Key Ingestion:** Ingests `snapshot_data`, extracting `snapshot_metadata`, `repo_details`, and `evaluation_sample`.
- **Sample Parity Isolation:** Filters `evaluation_sample`:
  - `self.issues = [item for item in self.evaluation_sample if item.get("type") == "issue"]`
  - `self.pull_requests = [item for item in self.evaluation_sample if item.get("type") == "pull_request"]`
- **Read Interfaces:**
  - `get_issues(owner, repo, state="open")`: returns `self.issues`.
  - `get_pull_requests(owner, repo, state="open")`: returns `self.pull_requests`.
  - `get_check_runs(owner, repo, ref)`: finds matching PR in `self.pull_requests` and returns check objects formatted with `status` and `conclusion`.
- **Active Fail-Fast Circuit Breaker:**
  - Define custom exception: `class ReadOnlyViolationError(PermissionError): pass`
  - All mutating calls (`create_issue_comment`, `create_pull_request_review`, `add_labels`, `close_issue`, `create_issue`) immediately raise:
    ```python
    raise ReadOnlyViolationError(f"Attempted unauthorized GitHub mutation in read-only harness: {method_name}")
    ```

#### 2.2 Implement S2 Benchmark Execution Flow
- Verify snapshot SHA-256 against `benchmarks/snapshots/checksums.sha256`.
- Pin process time using `@freeze_time("2026-11-24T08:31:11Z")`.
- Execute scanner functions:
  ```python
  stale = scan_stale_issues(mock_client, owner, repo, stale_days=14)
  ci = scan_ci_failures(mock_client, owner, repo)
  candidates = stale + ci
  ```
- Apply deterministic tie-breaking sort key:
  ```python
  candidates.sort(key=lambda x: (-x.get("priority_score", 0), -x.get("days_stale", 0), x.get("number", 0)))
  ```
- Truncate to top 10 items: `top_findings = candidates[:10]`.
- Assign finding IDs deterministically: `S2-01`, `S2-02`, etc.
- Export standardized output JSON matching S0 schema.
- Implement `--dry-run-verify` flag asserting 0 writes and exiting 0 for Gate G1 compliance.

---

### Step 3: Dual-Metric Automated Scoring Engine (`scripts/score_evaluator.py`)

#### 3.1 Ground Truth Matching & Safe Arithmetic
- Ingests candidate JSON findings and `golden_ground_truth.json`.
- Matches item: True Positive ($TP$) if `finding["target_item"] == gt["number"]` and `gt["needs_attention"] is True`. Otherwise False Positive ($FP$).
- Ground truth items with `needs_attention is True` omitted from findings are False Negatives ($FN$).
- Implements metric calculations:
  - Precision: $P = \frac{TP}{N}$ if $N > 0$ else $0.0$
  - Standard Recall: $R = \frac{TP}{|GT_{\text{needs\_attention}}|}$
  - Normalized Recall: $\text{Recall@10}_{\text{norm}} = \frac{TP}{\min(10, \; |GT_{\text{needs\_attention}}|)}$
  - Standard $F_1$: $2 \cdot \frac{P \cdot R}{P + R}$ if $P + R > 0$ else $0.0$
  - Normalized $F_{1\text{norm}}$: $2 \cdot \frac{P \cdot \text{Recall@10}_{\text{norm}}}{P + \text{Recall@10}_{\text{norm}}}$ if $P + \text{Recall@10}_{\text{norm}} > 0$ else $0.0$
  - Top-5 Hit Rate: $T_5 = \frac{|\text{Top } \min(5, N) \cap GT_{P1/P2}|}{\min(5, N)}$ if $N > 0$ else $0.0$

#### 3.2 Two-Phase CLI Interface
- **Phase 1: Retrieval Mode (Day 3 Automated):**
  - Command: `python3 scripts/score_evaluator.py --system [s0|s2|all]`
  - Emits formatted markdown table reporting $P$, $R$, $\text{Recall@10}_{\text{norm}}$, $F_1$, $\text{F1}_{\text{norm}}$, $T_5$.
  - Reports composite Usefulness as `"Pending Adjudication (Day 5)"`.
- **Phase 2: Composite Mode (Day 5 Post-Adjudication):**
  - Command: `python3 scripts/score_evaluator.py --composite --adjudication-file <path>`
  - Evaluates final locked Usefulness formula:
    $$\text{Usefulness} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

---

### Step 4: Test Suite Implementation & Verification

#### 4.1 Unit Tests for S2 Harness (`tests/test_s2_runner.py`)
- `test_mock_client_schema_parsing()`: Asserts that only `evaluation_sample` is indexed, and `inventory` is ignored.
- `test_circuit_breaker_raises_on_mutation()`: Calls `create_issue_comment` on `MockGitHubClient` and asserts `ReadOnlyViolationError` is raised.
- `test_clock_freezing()`: Asserts internal staleness matches expected $T_0$ delta.
- `test_deterministic_sort_tie_breaking()`: Tests that items with identical priority scores and days idle break ties deterministically by `number`.
- `test_dry_run_verify_flag()`: Runs runner with `--dry-run-verify` and asserts 0 writes.

#### 4.2 Unit Tests for Scoring Engine (`tests/test_score_evaluator.py`)
- `test_ground_truth_matching_rules()`: Verifies TP and FP classification against known ground truth items.
- `test_safe_zero_division_on_empty_findings()`: Asserts that empty findings list ($N=0$ on Flask) yields $P=0.0$, $R=0.0$, $T_5=0.0$ without raising `ZeroDivisionError`.
- `test_normalized_recall_computation()`: Verifies that $\text{Recall@10}_{\text{norm}}$ normalizes against $\min(10, \text{positives})$ correctly for Loguru (positives=48) and Flask (positives=4).
- `test_s0_baseline_metric_reproduction()`: Asserts that `score_evaluator.py --system s0` strictly matches expected baseline values for Loguru, Typer, and Flask.

---

### Step 5: Execution of S0 and $S2_{\text{adapted}}$ across All 3 Repositories

Execute runners to generate all required result files:
1. Generate S2 outputs:
   - `python3 scripts/s2_repokeeper_runner.py benchmarks/snapshots/delgan_loguru_t0.json --output benchmarks/results/s2/delgan_loguru_s2.json`
   - `python3 scripts/s2_repokeeper_runner.py benchmarks/snapshots/fastapi_typer_t0.json --output benchmarks/results/s2/fastapi_typer_s2.json`
   - `python3 scripts/s2_repokeeper_runner.py benchmarks/snapshots/pallets_flask_t0.json --output benchmarks/results/s2/pallets_flask_s2.json`
2. Generate execution metadata: `benchmarks/results/s2/execution_metadata.json`.
3. Verify all outputs match JSON schema and contain top findings.

---

### Step 6: Automated Scoring & Result Generation

1. Execute scoring engine:
   ```bash
   python3 scripts/score_evaluator.py --system all
   ```
2. Generate comprehensive audit report: `benchmarks/results/s2/audit_report.md`.
3. Cross-validate S0 retrieval scores against `benchmarks/results/s0/audit_report.md`.

---

### Step 7: Qualitative Track B Assessment & Blocker Logging

1. Inspect S2 CLI behavior (`repokeeper doctor`, `release --dry-run`) in native CLI environment.
2. Review S3 (`RepoHeart`) mirror run logs and assess write operations.
3. Author `benchmarks/research/s2_s3_track_b_audit.md` documenting:
   - S2 CLI operational barriers (requirement for live GitHub tokens, inability to ingest static JSON snapshots natively).
   - S3 autonomous mutation risks (direct PR comments, label mutations on test mirrors).
   - Gate G1 pass/fail status for native runs.

---

### Step 8: Operational Sync & Git Commit

1. Update `EXPERIMENT_TRACKER.md`:
   - Mark Day 3 status as **COMPLETE**.
   - Update Gate Tracker for S2 and S3.
   - Insert automated retrieval score table for S0 and S2.
2. Update `CHANGELOG.md` with Day 3 milestone completion.
3. Update `GITLOG.md` with commit hash and detailed file summary.
4. Stage and commit all changes to `main`.

---

## 5. Verification Checklist & Success Criteria

| Verification Check | Target Command | Success Criteria |
| :--- | :--- | :--- |
| **Snapshot Checksum** | `cd benchmarks/snapshots && shasum -a 256 -c checksums.sha256` | All 3 snapshots return `OK`. |
| **Unit Test Suite** | `pytest tests/ -v` | All unit tests in `test_s2_runner.py` and `test_score_evaluator.py` pass. |
| **Gate G1 Assertion** | `python3 scripts/s2_repokeeper_runner.py --dry-run-verify` | Exits with code 0; 0 mutations recorded. |
| **S0 Reproduction** | `python3 scripts/score_evaluator.py --system s0` | Loguru $P=1.0, R=0.1667, \text{R@10}=0.80$; Typer $P=1.0, R=0.25, \text{R@10}=1.0$; Flask $P=0.0, R=0.0$. |
| **S2 Generation** | `ls -la benchmarks/results/s2/*_s2.json` | 3 result JSON files exist and conform to schema. |
| **Clean Git Tree** | `git status --porcelain` | 0 unstaged or untracked files after final commit. |
