# Stage 9 Implementation Readiness Report

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Reviewers:** `egm-implementation-readiness` (Tech Lead), `egm-codebase-details` (Codebase Auditor), `egm-style` (Technical Copy Editor)
* **Audit Scope:** `DetailedRange` (Lines 178–239)

---

## Executive Summary

Stage 9 audited the Detailed Implementation Plan and Verification Plan against the Implementation Readiness Standard and actual codebase reality in `repo-lighthouse`.

The review surfaced **4 Blockers**, **8 Majors**, and **6 Nits**. 

Key implementation hurdles:
1. **Broken Verification Path & Filenames (Blocker):** The snapshot verification command fails out of the box because `checksums.sha256` is inside `benchmarks/snapshots/`, not repo root, and indexed filenames are `delgan_loguru_t0.json`, `fastapi_typer_t0.json`, and `pallets_flask_t0.json` (not truncated names).
2. **Missing Package & Interface Contract for `RepoKeeper` (Blocker):** The plan leaves `RepoKeeper` sourcing, packaging, import paths, function signatures, return types, and priority ranking algorithms completely unstated.
3. **Snapshot Schema Mismatch & Inventory Leakage (Blocker):** Root keys `["issues", "pull_requests"]` do not exist. Items are co-mingled in `evaluation_sample` and `inventory`. The mock client must explicitly serve `evaluation_sample` partitioned by `"type"`; serving `inventory` causes ungrounded False Positives against `golden_ground_truth.json`.
4. **Undefined Ground-Truth Matching & Safe Math (Blocker):** True positive matching criteria, $T_5$ definition, and division-by-zero handling on Flask ($N=0$) are missing.
5. **Generator Source-of-Truth Regression (Blocker):** Modifying `ground_truth_report.md` directly will be overwritten on the next run of `scripts/prepare_ground_truth.py`, which hardcodes `(Substantial Agreement)`.
6. **Decoupling Retrieval from Human Adjudication (Major):** Automated scoring on Day 3 can only compute retrieval metrics ($P, R, F_1, T_5$); human scores ($\overline{A}, EA, UCC$) must be marked "Pending" or ingested via an explicit adjudication file.
7. **Day 3/Day 5 Scope Sequencing (Major):** `scripts/build_blind_packet.py` depends on Day 4's S4 briefs and belongs in Day 5.

---

## Detailed Findings

### 1. Verification Path & Filename Invalidation
* **Reviewer:** `egm-implementation-readiness` & `egm-codebase-details`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 221–223 (`Verification Plan`)
* **Finding:** Command `cd /Users/amankumar/Aman/Agents/repo-lighthouse && sha256sum -c checksums.sha256` fails because `checksums.sha256` is at `benchmarks/snapshots/checksums.sha256`, and the hashed files are `delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json` (not `loguru_t0.json`, etc.).
* **Guidance:** Update command to:
  ```bash
  cd benchmarks/snapshots && sha256sum -c checksums.sha256
  ```
  (or `shasum -a 256 -c checksums.sha256` for macOS).

### 2. Missing Packaging Sourcing & Interface Signatures for `RepoKeeper`
* **Reviewer:** `egm-implementation-readiness`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 202–206 (`scripts/s2_repokeeper_runner.py`)
* **Finding:** The plan does not state how `RepoKeeper` is packaged (pip package, submodule, local directory), its import paths, function signatures, return structures, or priority sorting rules for top-10 truncation.
* **Guidance:** Specify package source, exact imports, function signatures, return object models, and the exact deterministic tie-breaking sort key for top-10 selection.

### 3. Snapshot Schema Mismatch & Inventory Leakage in `MockGitHubClient`
* **Reviewer:** `egm-implementation-readiness` & `egm-codebase-details`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 202–206 (`scripts/s2_repokeeper_runner.py`)
* **Finding:** Root keys `["issues", "pull_requests"]` do not exist in snapshots. Snapshot root keys are `["snapshot_metadata", "repo_details", "recent_commits_on_default_branch", "inventory", "evaluation_sample"]`. Furthermore, `golden_ground_truth.json` only labels the 143 items in `evaluation_sample`. If `MockGitHubClient` serves `inventory`, unsampled items will be treated as False Positives, distorting S2 precision.
* **Guidance:** Explicitly document that `MockGitHubClient` parses `snapshot["evaluation_sample"]`, filters by `item["type"] == "issue"` vs `item["type"] == "pull_request"`, and maps check runs.

### 4. Undefined Ground-Truth Matching Rules & Division-by-Zero Handling
* **Reviewer:** `egm-implementation-readiness`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 207–211 (`scripts/score_evaluator.py`), Lines 227–232
* **Finding:** Matching rules between findings and ground truth are unstated. On Flask ($N=0$), standard $P = TP / N = 0/0$ will crash with `ZeroDivisionError`.
* **Guidance:** Formally specify matching criterion (`target_item == gt["number"]` and `gt["needs_attention"] == True`), $T_5$ definition ($\min(5, N)$), and safe math ($P = TP / N \text{ if } N > 0 \text{ else } 0.0$).

### 5. Generator Source-of-Truth Omission for Ground Truth Report
* **Reviewer:** `egm-codebase-details`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 182–186 (`Target Files §1`)
* **Finding:** `benchmarks/ground_truth/ground_truth_report.md` is generated by `scripts/prepare_ground_truth.py#L389-L423`, which hardcodes `(Substantial Agreement)`. Editing only the Markdown file ensures that running `prepare_ground_truth.py` will overwrite the report and restore the inaccurate label.
* **Guidance:** Add `scripts/prepare_ground_truth.py` (Modify) to the plan, updating lines 399–400 to emit Landis & Koch "Moderate Agreement" and generate the 5-point warning alert.

### 6. Conflation of Automated Retrieval with Human Blind Scores in `score_evaluator.py`
* **Reviewer:** `egm-implementation-readiness` & `egm-codebase-details`
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 207–211 (`scripts/score_evaluator.py`)
* **Finding:** Line 209 mandates that `score_evaluator.py` compute $\overline{A}, EA, UCC$, but these metrics require human blind scoring. An automated script ingesting finding JSONs and ground truth cannot compute these on Day 3.
* **Guidance:** Segment `score_evaluator.py` into two phases: Phase 1 (automated retrieval metrics) and Phase 2 (composite score when `--adjudication-file` is passed, otherwise marking Usefulness as `"Pending"`).

### 7. Lifecycle Sequencing Paradox in Day 3 Deliverable `build_blind_packet.py`
* **Reviewer:** `egm-implementation-readiness` & `egm-codebase-details`
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 212–216 (`scripts/build_blind_packet.py`)
* **Finding:** The script requires loading S0, S2, and S4 findings, but S4 does not exist until Day 4, and blinding occurs on Day 5.
* **Guidance:** Relocate `build_blind_packet.py` to Day 5 deliverables.

### 8. Output Filename Inconsistency Across Benchmark Results
* **Reviewer:** `egm-codebase-details`
* **Severity:** 🟡 Major
* **Affected Scope:** Line 204 (`scripts/s2_repokeeper_runner.py`)
* **Finding:** S0 outputs follow `benchmarks/results/s0/{repo_slug}_s0.json`. S2 specifying `{repo}_findings.json` introduces naming friction.
* **Guidance:** Standardize output naming to `benchmarks/results/s2/{repo_slug}_s2.json` (e.g., `delgan_loguru_s2.json`).

### 9. Ambiguous Action Tagging on Non-Existent File
* **Reviewer:** `egm-codebase-details` & `egm-style`
* **Severity:** 🟡 Major
* **Affected Scope:** Line 207 (`scripts/score_evaluator.py`)
* **Finding:** Tagged as `(Modify / Create)`, but the file does not exist.
* **Guidance:** Update label to `#### 6. scripts/score_evaluator.py (Create)`.

### 10. Inconsistent Mutation Assertion Interface
* **Reviewer:** `egm-style`
* **Severity:** 🟡 Major
* **Affected Scope:** Line 204 vs Line 226
* **Finding:** Line 204 asserts `write_count == 0` while Line 226 asserts `len(intercepted_writes) == 0`.
* **Guidance:** Standardize on a single assertion contract (`len(intercepted_writes) == 0`).

### 11. Missing Unblinding Key Specification
* **Reviewer:** `egm-implementation-readiness`
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 212–216 (`scripts/build_blind_packet.py`)
* **Finding:** The script tokenizes findings to `EVAL-ITEM-XXXX` but does not specify creating and storing the private unblinding key mapping (`.blind_evaluation_key.json`).
* **Guidance:** Specify writing `benchmarks/results/.blind_evaluation_key.json` mapping tokens back to `{system, repo, finding_id}`.

### 12. Uncalibrated Claim of Eliminating Evaluator Bias
* **Reviewer:** `egm-style`
* **Severity:** 🟡 Major
* **Affected Scope:** Line 215
* **Finding:** Claiming blinding "eliminates evaluator bias" is absolutist.
* **Guidance:** Calibrate to: "mitigating provenance bias and rater preconceptions."

### 13. Missing Metric Symmetry in Flask Verification Criterion
* **Reviewer:** `egm-style`
* **Severity:** 🟢 Nit
* **Affected Scope:** Line 232
* **Finding:** Omits `$\text{F1}_{\text{norm}} = 0.0000$`.
* **Guidance:** Include both standard and normalized F1 for Flask.

### 14. Hardcoded Author-Specific Absolute Path in Shell Verification
* **Reviewer:** `egm-codebase-details` & `egm-style`
* **Severity:** 🟢 Nit
* **Affected Scope:** Line 222
* **Finding:** Hardcodes `/Users/amankumar/Aman/Agents/repo-lighthouse`.
* **Guidance:** Use relative paths.

### 15. Non-Navigable File References in Header List
* **Reviewer:** `egm-codebase-details` & `egm-style`
* **Severity:** 🟢 Nit
* **Affected Scope:** Lines 182, 187, 192, 197, 202, 207, 212
* **Finding:** File targets are plain inline monospace text rather than clickable markdown links.
* **Guidance:** Convert to standard markdown links.

### 16. Extraneous Conversational Watermark
* **Reviewer:** `egm-style`
* **Severity:** 🟢 Nit
* **Affected Scope:** Line 239 (`*Drafted with EGM*`)
* **Finding:** Assistant watermark should be removed from production specifications.
* **Guidance:** Remove line 239.
