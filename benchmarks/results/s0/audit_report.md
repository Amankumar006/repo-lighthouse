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

### C. Valid Evidence Links
- **URL Schema:** Validated that all generated evidence links strictly match:
  `^https://github.com/{repo}/(issues|pull)/{number}$`.
- **Type Accuracy:** Pull requests link to `/pull/{num}` and issues link to `/issues/{num}`.
- **Substantiation:** Every finding's target item number matches the item number in the URL.

---

## 2. Evaluation Results Summary Across Repositories

| Repository | Snapshot Total | Sampled Evaluated | Total Candidates | Top-10 Findings Generated | Primary Categories Identified |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Delgan/loguru`** | 278 | 60 | 8 | 8 | 4 Bug Reports, 4 Unanswered Community Issues |
| **`fastapi/typer`** | 73 | 60 | 10 | 10 | 7 Failing CI PRs, 3 Bug Reports |
| **`pallets/flask`** | 23 | 23 | 0 | 0 | *(None - Valid False Positive Control)* |

---

## 3. Analysis & Key Observations

1. **`Delgan/loguru`:** The baseline accurately surfaced active bug reports and community issues with 0 maintainer replies idle for $> 7$ days. Because Dependabot PRs in loguru passed CI or were closed, they did not trigger Rule 1, prioritizing real community reports.
2. **`fastapi/typer`:** Captured 7 open community PRs with failing CI checks (e.g., test failures, lint errors) that block maintainer merge, plus 3 bug reports.
3. **`pallets/flask` (Control Repository):** S0 generated **0 findings**. In `pallets/flask`, all open issues have maintainer responses, and the open PRs do not have failing CI checks. S0 correctly abstained from inventing issues, confirming zero false positives on a clean queue.
