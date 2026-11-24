# S0 Heuristic Baseline: Implementation Audit & Output Analysis

**Evaluator:** Aman Kumar  
**System Evaluated:** `S0_heuristic_baseline` ([scripts/s0_baseline.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s0_baseline.py))  
**Date:** 2026-11-24  
**Track:** Track A (Controlled Frozen Quality Benchmark)  

---

## 1. Implementation Audit

The implementation of `scripts/s0_baseline.py` was audited against three mandatory criteria:

### A. Deterministic Ordering
- **Sort Key:** Findings are sorted using a tuple key: `(-heuristic_score, -target_item)`:
  ```python
  findings.sort(key=lambda x: (x["heuristic_score"], x["target_item"]), reverse=True)
  ```
- **Finding ID Re-indexing:** Finding IDs (`S0-01`, `S0-02`, etc.) are assigned strictly *after* sorting.
- **Verification:** Re-running the baseline script 3 consecutive times produces identical SHA-256 output hashes.

### B. Correct Check-Status Handling
- **Terminal Failure States:** Properly detects all GitHub Actions non-success conclusion states:
  `["failure", "timed_out", "action_required", "startup_failure", "cancelled"]`.
- **Status Gating:** Verifies that items are in `state == "open"`. Completed passing checks (`conclusion == "success"`) and skipped checks (`conclusion == "skipped"`) are correctly ignored.

### C. Evidence Link Validation vs Evidence Accuracy (EA)
- **URL Schema Validation:** All generated evidence links match `^https://github.com/{repo}/(issues|pull)/{number}$` with correct `/pull/` vs `/issues/` routing.
- **Critical Distinction:** Syntactic link validity is a mechanical prerequisite, **not Evidence Accuracy ($EA$)**. Under the pre-registered rubric (Section 5), $EA$ strictly measures whether the linked content *directly substantiates the factual claim*. S0's claims (e.g., claiming PRs have failing checks or issues lack maintainer responses) must undergo human claim-substantiation auditing before recording a final $EA$ score.
- **Actionability Scoring Notice:** Actionability ($\overline{A}$) cannot be recorded as 1.0 by default simply because S0 is deterministic. Human raters must evaluate S0's 18 generated findings blind using the pre-registered 0/1/2 rubric.

---

## 2. Evaluation Results Summary Across Repositories

| Repository | Snapshot Total | Sampled Evaluated | Total Candidates | Top-10 Findings Generated | Primary Categories Identified |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Delgan/loguru`** | 278 | 60 | 8 | 8 | 4 Bug Reports, 4 Unanswered Community Issues |
| **`fastapi/typer`** | 73 | 60 | 10 | 10 | 7 Failing CI PRs, 3 Bug Reports |
| **`pallets/flask`** | 23 | 23 | 0 | 0 | *(None - Low-Backlog Control)* |

---

## 3. Analysis & Key Observations

1. **`Delgan/loguru`:** The baseline accurately surfaced active bug reports and community issues with 0 maintainer replies idle for $> 7$ days. Because Dependabot PRs in loguru passed CI or were closed, they did not trigger Rule 1, prioritizing real community reports. (Note: Loguru sample contains 48 ground-truth positives, structurally capping unnormalized recall at $\le 20.8\%$).
2. **`fastapi/typer`:** Captured 7 open community PRs with failing CI checks (e.g., test failures, lint errors) that block maintainer merge, plus 3 bug reports.
3. **`pallets/flask` (Low-Backlog Control):** S0 generated **0 findings**. While `pallets/flask` acts as a low-backlog control to test false-positive resistance on a tightly managed repository, ground truth identified 4 of 23 sampled items needing attention (P2/P3 maintenance items). S0's zero findings passed the false-positive gate but yielded 0% recall on Flask, demonstrating the limitation of coarse heuristics on low-backlog repositories.
