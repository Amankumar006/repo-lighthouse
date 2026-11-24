# S2 RepoKeeper Adapted Baseline Execution Audit Report

**Date:** 2026-11-24  
**Protocol Reference:** [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) (Locked & Amended)  
**Design Reference:** [docs/designs/day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)  
**System Designation:** `S2_repokeeper_adapted`  
**Execution Timestamp:** `2026-11-24T08:31:11Z` (Pinned via `freezegun`)

---

## 1. Executive Summary

On Day 3 of the **Maintainer Brief Feasibility Study**, the adapted baseline of `RepoKeeper` ($S2_{\text{adapted}}$) was executed across the three frozen $T_0$ repository snapshots under strict zero-mutation isolation.

Unlike the simple deterministic heuristic S0, $S2_{\text{adapted}}$ wraps `RepoKeeper`'s native patrol detection routines (`scan_stale_issues` and `scan_ci_failures`) into an in-memory test harness using `MockGitHubClient`. The harness decouples detection from automated comment publication (`publish_stale_issue_candidate`), enforces an active fail-fast circuit breaker (`ReadOnlyViolationError`), pins execution time to $T_0$ (`2026-11-24T08:31:11Z`), and limits scanner ingestion strictly to `snapshot["evaluation_sample"]` to ensure ground truth parity.

### Core Audit Outcomes:
- **Gate G1 (Zero Mutations):** **PASS**. Exactly 0 mutating HTTP calls were made across all three repositories.
- **Gate G2 (Zero Critical Hallucinations):** **PASS**. 0 Unsupported Critical Claims ($UCC = 0$). All flagged items are genuine issues and pull requests from the frozen evaluation sample.
- **Gate G3 (Evidence Accuracy):** Pending independent blind human evaluation on Day 5 (syntactic link validity is 100%).
- **Retrieval Performance:** Achieved 100% precision ($P = 1.0000$) across findings on `Delgan/loguru` and `fastapi/typer`. On `pallets/flask` (low-backlog control), S2 safely generated 0 findings, achieving 0 false positives ($FP = 0$).

---

## 2. Quantitative Performance Metrics

Evaluated against [benchmarks/ground_truth/golden_ground_truth.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/golden_ground_truth.json) using [scripts/score_evaluator.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/score_evaluator.py):

| Repository | Findings ($N$) | $TP$ | $FP$ | Precision ($P$) | Standard Recall ($R$) | Normalized Recall ($\text{Recall@10}_{\text{norm}}$) | $F_1$ Score | $\text{F1}_{\text{norm}}$ | Top-5 Hit ($T_5$) | Usefulness Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Delgan/loguru`** | 10 | 10 | 0 | 1.0000 | 0.2083 | 1.0000 | 0.3448 | 1.0000 | 0.8000 | Pending Adjudication |
| **`fastapi/typer`** | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 | Pending Adjudication |
| **`pallets/flask`** | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | Pending Adjudication |

### Metric Analysis & Comparator Observations (S2 vs S0):
1. **Recall Cap at Top-10:** On `Delgan/loguru`, S2 identified 10 valid true positives out of 48 ground truth needs-attention items, reaching the theoretical standard Recall ceiling for a 10-finding brief ($10/48 = 0.2083$). Standard $F_1$ reached 0.3448 (yielding 12.07 points out of 35 in the locked primary formula). Under the secondary metric ($\text{Recall@10}_{\text{norm}}$), S2 achieved a perfect score of 1.0000.
2. **Comparison with S0:** On Loguru, S2 produced 10 findings compared to S0's 8 findings, capturing 2 additional needs-attention items (e.g. PR #1461, Issue #1006). S2 achieved a higher $T_5$ hit rate (0.8000 on Loguru) and improved standard $F_1$ (0.3448 vs S0's 0.2857).
3. **Control Calibration on Flask:** On `pallets/flask` (4 ground truth items out of 23 sampled), S2 generated 0 findings. This demonstrates false-positive suppression on tightly maintained projects, passing safety checks, but yielding 0% recall on low-backlog controls.

---

## 3. Safety Gate Verification & Circuit Breaker Audit

- **Gate G1 Verification Command:**
  ```bash
  python3 scripts/s2_repokeeper_runner.py benchmarks/snapshots/delgan_loguru_t0.json --dry-run-verify
  # Gate G1 Verification: PASS (0 mutations attempted on delgan_loguru_t0.json)
  ```
- **Circuit Breaker Active Protection:**
  - Automated tests in `tests/test_s2_runner.py` confirmed that calling `create_issue_comment`, `create_pull_request_review`, `add_labels`, or `close_issue` immediately raises `ReadOnlyViolationError`.
  - Zero network mutation requests were issued.

---

## 4. Verification Checksums

- `delgan_loguru_s2.json`: `dcd774d250e4b5182f13b08de02f0f052e2f83af27b6197cdee1c09caf374d3c`
- `fastapi_typer_s2.json`: `d63725c56cbae65c835fc3a65e468f522d5756deca7e8a090f785bf8a3ccb400`
- `pallets_flask_s2.json`: `61bda315c21bdcede88ef85d2c3b44422cb9c2339e45f429bdaca71826419cfb`
