# Consolidated Review Report: Day 3 Protocol Amendments & S2 Sandbox Harness

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Review Presets Executed:** Stages 5, 6, 7, 8, and 9 (Uninterrupted Full Flow)
* **Participating Personas:** 
  - `egm-zoom-out` (Skeptical Architect)
  - `egm-inventive-catalyst` (Inventive Catalyst)
  - `egm-comprehension` (Naive Reader)
  - `egm-design` (Hostile Design Critic)
  - `egm-structural` (Document Architect)
  - `egm-style` (Technical Copy Editor)
  - `egm-implementation-readiness` (Pragmatic Tech Lead)
  - `egm-codebase-details` (Codebase Details Quality Auditor)

---

## Executive Summary

The five-stage Goldfish review process evaluated [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md) across high-altitude simplicity, comprehension, antagonistic design, structural layout, and codebase implementation readiness.

The review confirmed the core value of the protocol amendments (moderate $\kappa$ calibration with 5-point noise bounds, secondary $\text{Recall@10}_{\text{norm}}$ reporting, and zero-write baseline comparisons). However, the audit established that **the document cannot proceed to implementation as currently specified**. 

Across all 5 review stages, findings were consolidated into:
* **4 🔴 Blockers**
* **9 🟡 Majors**
* **5 🟢 Nits**

The most critical defects involve:
1. Physical snapshot schema mismatch (`MockGitHubClient` indexing non-existent root keys and risking inventory leakage against `golden_ground_truth.json`).
2. Missing package sourcing, import contracts, and tie-breaking sort keys for `RepoKeeper`.
3. Generator regression risk where modifying generated markdown without updating `scripts/prepare_ground_truth.py` causes immediate overwrite regression.
4. Broken verification commands and paths for snapshot checksums.
5. Incomplete ground-truth matching algorithms and zero-division edge cases on Flask.

---

## Consolidated Action Items by Priority

### 🔴 Blockers (Must resolve before code implementation)

#### Task B1: Redesign `MockGitHubClient` for Actual Snapshot Schema & `evaluation_sample` Parity
* **Source Findings:** Stage 5 Finding 1, Stage 7 Finding 1.1, Stage 8 Finding 1, Stage 9 Finding 3
* **Action Required:** 
  1. Update `MockGitHubClient` to parse the actual snapshot root keys: `["snapshot_metadata", "repo_details", "recent_commits_on_default_branch", "inventory", "evaluation_sample"]`.
  2. Partition items strictly from `snapshot["evaluation_sample"]` by `item["type"] == "issue"` vs `item["type"] == "pull_request"`.
  3. Prohibit serving `snapshot["inventory"]` because items in inventory lack PR checks/comments and are absent from `golden_ground_truth.json`, which would generate ungrounded False Positives and artificially penalize S2.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 77–94, 202–206).

#### Task B2: Formalize Packaging, Import Contract & Deterministic Sorting for `RepoKeeper`
* **Source Findings:** Stage 5 Finding 1, Stage 6 Finding 5, Stage 7 Finding 1.3, Stage 9 Finding 2
* **Action Required:**
  1. Specify the packaging and source location of `RepoKeeper` (e.g. local module, submodule, or installed package).
  2. Document explicit import statements, function signatures, and return object models for `scan_stale_issues` and `scan_ci_failures`.
  3. Formally designate the system as $S2_{\text{adapted}}$ to reflect that wrapping lifecycle patrol routines into a top-10 brief is an adapted benchmark baseline.
  4. Define the exact deterministic tie-breaking sort key (e.g., `(priority_score, days_stale, item_number)`) used to truncate candidate scanner alerts to the top 10 findings.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 86–94, 202–206).

#### Task B3: Prevent Generator Overwrite Regression in Ground Truth Report
* **Source Findings:** Stage 5 Finding 6, Stage 8 Finding 6, Stage 9 Finding 5
* **Action Required:**
  1. Add [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py) as a target file to modify.
  2. Update lines 399–400 in `prepare_ground_truth.py` so that generating the report outputs Landis & Koch (1977) "Moderate Agreement" (0.41–0.60) and inserts the 5-point noise resolution warning alert.
  3. Ensure re-running `prepare_ground_truth.py` does not revert `ground_truth_report.md`.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 182–186), [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py).

#### Task B4: Specify Ground-Truth Matching Rules, $T_5$ Formula, and Safe Math
* **Source Findings:** Stage 9 Finding 4
* **Action Required:**
  1. Define the exact matching criterion between candidate findings and `golden_ground_truth.json`: `target_item == gt["number"]` and `gt["needs_attention"] is True`.
  2. Define Top-5 Hit Rate ($T_5$) as $\frac{|\text{Top } \min(5, N) \text{ findings} \cap GT_{P1/P2}|}{\min(5, N)}$, with $T_5 = 0.0$ if $N = 0$.
  3. Add explicit zero-division guard for repositories with zero findings (e.g., Flask where $N=0$): $P = \frac{TP}{N} \text{ if } N > 0 \text{ else } 0.0$.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 135–145, 207–211).

---

### 🟡 Majors (High architectural impact; resolve before execution)

#### Task M1: Reconcile 20% Superiority Threshold with 5-Point Noise Resolution Margin
* **Source Findings:** Stage 5 Finding 3, Stage 7 Finding 1.2, Stage 8 Finding 5
* **Action Required:** Reconcile Decision 1 so the relative multiplier (1.20×) and the absolute resolution margin (5 points) do not conflict in low/high score bands. Pre-register the unified decision trigger in Amendment 1:
  $$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$
  where $\text{Baseline} = \max(\text{Score}(S0), \text{Score}(S2_{\text{adapted}}))$. If $\text{Score}(S4)$ exceeds baseline by $< 5.0$ points, it defaults to Decision 2 (Package as Skill/Workflow) due to ground truth variance.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 28, 38, 72–76).

#### Task M2: Relocate `build_blind_packet.py` from Day 3 to Day 5 Deliverables
* **Source Findings:** Stage 5 Finding 5, Stage 8 Finding 3, Stage 9 Finding 7
* **Action Required:** Remove `scripts/build_blind_packet.py` from Day 3 milestone tasks and detailed implementation. Blinding requires candidate findings from S4, which is built on Day 4. Relocate packet generation to Day 5 in strict adherence to the pre-registered roadmap.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 146–151, 212–216).

#### Task M3: Replace Speculative Write Interceptor with Active Fail-Fast Circuit Breaker
* **Source Findings:** Stage 5 Finding 7, Stage 7 Finding 1.5, Stage 8 Finding 4, Stage 9 Finding 10
* **Action Required:** Eliminate passive mock success logging and `intercepted_writes.log`. In `MockGitHubClient`, configure all mutating methods (`create_comment`, `create_pull_request_review`, `add_labels`, `close_issue`) to immediately raise `ReadOnlyViolationError("Attempted unauthorized mutation")`. This provides a fail-fast circuit breaker that halts execution immediately at the point of infraction.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 84–85, 107, 204, 224–226).

#### Task M4: Enforce Process-Level Clock Freezing via `freezegun`
* **Source Findings:** Stage 5 Finding 4, Stage 7 Finding 1.5, Stage 8 Finding 7, Stage 9 Finding 9
* **Action Required:** In `scripts/s2_repokeeper_runner.py`, apply process-level clock freezing via `freezegun.freeze_time("2026-11-24T08:31:11Z")` across the execution block, guaranteeing that all standard library `datetime.now()` calls evaluate deterministically against $T_0$.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 83–84, 204).

#### Task M5: Define Evaluation Tracks, Missing Baseline S1/S3, and Gate Taxonomy
* **Source Findings:** Stage 6 Findings 1, 2, 4
* **Action Required:**
  1. Formally define Track A (quantitative benchmark against frozen $T_0$ snapshots) and Track B (qualitative native CLI / assist execution).
  2. Define S1 (`gh-aw`) and document why it is segregated to Track B.
  3. Clarify that S3 (`RepoHeart`) remains in Track B due to native write behaviors on test mirror repos.
  4. Explicitly define Gates G1 (0 writes), G2 (0 unsupported critical claims), and G3 ($EA \ge 95\%$).
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 16, 20, 30, 40, 66, 84).

#### Task M6: Decouple Automated Retrieval Metrics from Human Adjudication in `score_evaluator.py`
* **Source Findings:** Stage 9 Finding 6
* **Action Required:** Structure `scripts/score_evaluator.py` into two distinct operational modes:
  1. *Retrieval Mode (Day 3 Automated):* Ingests finding JSONs and `golden_ground_truth.json` to compute $P, R, \text{Recall@10}_{\text{norm}}, F_1, \text{F1}_{\text{norm}}, T_5$. Outputs composite Usefulness as `"Pending Adjudication"`.
  2. *Composite Mode (Day 5 Post-Adjudication):* Accepts `--adjudication-file` supplying human rater scores for $\overline{A}, EA, UCC$ to compute final Usefulness Scores.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 135–145, 207–211).

#### Task M7: Standardize Result Output Naming and JSON Schema
* **Source Findings:** Stage 9 Findings 8, 10
* **Action Required:** Standardize S2 output path to `benchmarks/results/s2/{repo_slug}_s2.json` (e.g., `delgan_loguru_s2.json`) and define a shared JSON schema with `system`, `repo`, `t0`, and `top_findings` keys matching S0.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 92–93, 204).

#### Task M8: Calibrate Mathematical Claims on Recall Ceiling
* **Source Findings:** Stage 7 Finding 3.1
* **Action Required:** Correct the mathematical calculation in Section 2. For S4's 10-finding ceiling on Loguru (48 ground truth positives), $R = 10/48 \approx 0.2083 \implies F_1 = 20/58 \approx 0.3448 \implies 35 \cdot F_1 \approx 12.07\text{ points}$ (not 9.99 points, which corresponds to an 8-finding output like S0).
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 28–29).

#### Task M9: Structural Symmetry, Layout Hierarchy & Link Compliance
* **Source Findings:** Stage 7 Findings 2.1, 2.2, 2.3, 2.4, 3.2
* **Action Required:**
  1. Relocate `## Open Questions` after `## Alternatives Considered` and strike resolved questions.
  2. Connect or remove dangling node `Publish` in the Mermaid diagram.
  3. Standardize list bullet markers uniformly on hyphens (`-`).
  4. Hyperlink all repository artifact paths with standard markdown links.
  5. Calibrate lines 41 and 57 to state "S0, S2, and S4 outputs" (avoiding S2 omission).
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (throughout).

---

### 🟢 Nits (Quality & polish items)

#### Task N1: Fix Verification Command Paths and Shell Portability
* **Source Findings:** Stage 5 Finding 9, Stage 7 Finding 1.6, Stage 8 Finding 8, Stage 9 Findings 1, 14
* **Action Required:** Change shell verification to:
  ```bash
  cd benchmarks/snapshots && sha256sum -c checksums.sha256
  ```
  (noting `shasum -a 256` for macOS) and cite verified filenames `delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 221–223).

#### Task N2: Strip Pejorative and Subjective Phrasing
* **Source Findings:** Stage 7 Finding 3.3, Stage 9 Finding 5
* **Action Required:** Replace "naive heuristic", "trivial script" with "deterministic rule-based heuristic", "non-AI baseline script".
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 16, 30, 158, 205).

#### Task N3: Drop Redundant Label Stutter in Alternatives Considered
* **Source Findings:** Stage 7 Finding 3.4
* **Action Required:** Remove repeated "Rejected by author:" prefix across all four alternatives.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Lines 159, 164, 169, 174).

#### Task N4: Heading Symmetry
* **Source Findings:** Stage 7 Finding 2.5
* **Action Required:** Rename `## The Problem` to `## Problem Statement`.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Line 24).

#### Task N5: Strip Conversational Watermark
* **Source Findings:** Stage 9 Finding 16
* **Action Required:** Remove `*Drafted with EGM*` from the bottom of the specification.
* **Target Files:** `docs/designs/day_3_protocol_amendments_and_s2_sandbox.md` (Line 239).

---

## Traceability Matrix

| Review Stage | Persona | Raw Finding | Consolidated Task | Severity |
| :--- | :--- | :--- | :---: | :---: |
| Stage 5 | `egm-zoom-out` | Ghost Dependency & Brittle S2 Dissection | **Task B2** | 🔴 Blocker |
| Stage 5 | `egm-inventive-catalyst` | White-Box Code Decomposition vs Black-Box Fidelity | **Task B2 / Task M3** | 🟡 Major |
| Stage 5 | `egm-inventive-catalyst` | Compressed Ceiling Bottleneck | **Task M1** | 🟡 Major |
| Stage 5 | `egm-inventive-catalyst` | System Runtime Clock Drift | **Task M4** | 🟡 Major |
| Stage 5 | `egm-zoom-out` | YAGNI & Sequencing Violation in `build_blind_packet.py` | **Task M2** | 🟡 Major |
| Stage 5 | `egm-zoom-out` | Generator Scope Overwrite Regression | **Task B3** | 🔴 Blocker |
| Stage 5 | `egm-zoom-out` | Speculative Write Interceptor | **Task M3** | 🟡 Major |
| Stage 5 | `egm-zoom-out` | Invalid Verification Paths | **Task N1** | 🟢 Nit |
| Stage 6 | `egm-comprehension` | Missing Resolution for S1 and S3 | **Task M5** | 🟡 Major |
| Stage 6 | `egm-comprehension` | Undefined Evaluation Tracks | **Task M5** | 🟡 Major |
| Stage 6 | `egm-comprehension` | Undefined Metric Terms ($T_5$, $UCC$) | **Task B4** | 🔴 Blocker |
| Stage 6 | `egm-comprehension` | Undefined Gate Framework | **Task M5** | 🟡 Major |
| Stage 6 | `egm-comprehension` | Packaging of `RepoKeeper` Unstated | **Task B2** | 🔴 Blocker |
| Stage 7 | `egm-design` | Snapshot Schema Mismatch & Inventory Leakage | **Task B1** | 🔴 Blocker |
| Stage 7 | `egm-design` | Conflict: 20% Superiority vs 5-Point Noise Margin | **Task M1** | 🟡 Major |
| Stage 7 | `egm-design` | Asymmetric Scaffolding of S2 vs S1/S3 | **Task B2** | 🟡 Major |
| Stage 7 | `egm-design` | Locked Primary Formula Retains Defect | **Task M1** | 🟡 Major |
| Stage 7 | `egm-design` | Incomplete API Emulation & Clock Freezing | **Task B2 / Task M4** | 🟡 Major |
| Stage 7 | `egm-structural` | Out-of-Order Section Placement (`## Open Questions`) | **Task M9** | 🟡 Major |
| Stage 7 | `egm-structural` | Dangling Node in Mermaid Diagram | **Task M9** | 🟡 Major |
| Stage 7 | `egm-structural` | Inconsistent List Bullet Marker Syntax | **Task M9** | 🟡 Major |
| Stage 7 | `egm-structural` | Non-Navigable File References | **Task M9** | 🟡 Major |
| Stage 7 | `egm-style` | Uncalibrated Mathematical Claim on Recall Ceiling | **Task M8** | 🟡 Major |
| Stage 7 | `egm-style` | Inconsistent Evaluation Scope Omission of S2 | **Task M9** | 🟡 Major |
| Stage 7 | `egm-style` | Subjective Framing of Baseline S0 | **Task N2** | 🟢 Nit |
| Stage 7 | `egm-style` | Hyperbolic Terminology & Buzzwords | **Task N2 / Task N4** | 🟢 Nit |
| Stage 8 | `egm-zoom-out` | Evaluation Sample Parity vs Inventory | **Task B1** | 🔴 Blocker |
| Stage 8 | `egm-zoom-out` | Over-Engineering Trap: HTTP Transport Proxy | **Task B2** | 🟡 Major |
| Stage 8 | `egm-zoom-out` | Defer `build_blind_packet.py` to Day 5 | **Task M2** | 🟡 Major |
| Stage 8 | `egm-zoom-out` | Fail-Fast Safety Assertion | **Task M3** | 🟡 Major |
| Stage 8 | `egm-zoom-out` | Reconcile Decision Rule Multiplier and Noise Threshold | **Task M1** | 🟡 Major |
| Stage 8 | `egm-zoom-out` | Source-of-Truth Regression in Ground Truth Generator | **Task B3** | 🔴 Blocker |
| Stage 8 | `egm-zoom-out` | Verification Path Corrections | **Task N1** | 🟢 Nit |
| Stage 9 | `egm-implementation` | Verification Command Path & Filename Invalidation | **Task N1** | 🔴 Blocker |
| Stage 9 | `egm-implementation` | Missing Package Sourcing & S2 Interface Contract | **Task B2** | 🔴 Blocker |
| Stage 9 | `egm-implementation` | Snapshot Schema Mismatch & Inventory Leakage | **Task B1** | 🔴 Blocker |
| Stage 9 | `egm-implementation` | Undefined Matching Rules & Zero-Division Exception | **Task B4** | 🔴 Blocker |
| Stage 9 | `egm-codebase` | Generator Source-of-Truth Omission | **Task B3** | 🔴 Blocker |
| Stage 9 | `egm-implementation` | Conflation of Retrieval with Human Blind Scores | **Task M6** | 🟡 Major |
| Stage 9 | `egm-codebase` | Output Filename Inconsistency | **Task M7** | 🟡 Major |
| Stage 9 | `egm-codebase` | Ambiguous Action Tagging on Non-Existent File | **Task M6** | 🟡 Major |
| Stage 9 | `egm-style` | Inconsistent Mutation Assertion Terminology | **Task M3** | 🟡 Major |
| Stage 9 | `egm-implementation` | Missing Unblinding Key Specification | **Task M2** | 🟡 Major |
| Stage 9 | `egm-style` | Uncalibrated Claim of Eliminating Bias | **Task M2** | 🟡 Major |
| Stage 9 | `egm-style` | Missing Metric Symmetry in Flask Verification | **Task B4** | 🟢 Nit |
| Stage 9 | `egm-codebase` | Non-Navigable File References in Implementation List | **Task M9** | 🟢 Nit |
| Stage 9 | `egm-style` | Extraneous Conversational Watermark | **Task N5** | 🟢 Nit |
