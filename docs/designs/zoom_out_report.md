# Stage 5 Initial Zoom Out Review Report

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Reviewers:** `egm-zoom-out` (Skeptical Architect), `egm-inventive-catalyst` (Inventive Catalyst)
* **Audit Scope:** Lines 1–239 (Full File)

---

## Executive Summary

Stage 5 evaluated the high-altitude simplicity, YAGNI compliance, and technical compromises of the Day 3 protocol amendments and sandboxed S2 execution architecture. The reviewers identified 1 Blocker, 5 Major findings, and 4 Nit observations.

Key systemic tensions center on:
1. **White-Box Dissection vs. Black-Box Fidelity:** Decomposing `RepoKeeper` into internal Python subroutines with custom mocked SDK objects risks evaluating a fragile synthetic harness rather than the actual tool.
2. **Runtime Temporal Determinism:** Freezing `MockGitHubClient` does not freeze `datetime.now()` for tools calculating staleness via Python's standard library.
3. **Sequencing and YAGNI Violations:** Blinding utilities (`build_blind_packet.py`) depend on Day 4 deliverables (`S4`), violating Day 3 milestones.
4. **Generator Drift:** Reclassifying $\kappa$ in generated markdown without updating `scripts/prepare_ground_truth.py` creates immediate regression risks upon re-running.

---

## Detailed Findings

### 1. Ghost Dependency & Brittle Internal S2 Dissection
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🔴 Blocker
* **Affected Scope:** Section "Technical Plan" (Lines 77–94) and Section "Detailed Implementation Plan" (Lines 202–206)
* **Rationale:** The architecture proposes importing internal private Python functions (`scan_stale_issues` and `scan_ci_failures`) and constructing a custom `MockGitHubClient` to emulate GitHub API responses and freeze datetime for `RepoKeeper` (S2). This introduces two critical architectural flaws:
  1. *Missing Dependency Specification:* The document provides zero architectural context on where `RepoKeeper` is sourced (PyPI package, vendored submodule, or external repository). There is no specification of how `scripts/s2_repokeeper_runner.py` imports it.
  2. *Evaluating a Mock Simulator, Not the Tool:* In native usage, `RepoKeeper` is a CLI tool (`repokeeper doctor`, `release --dry-run`). When S1 (`gh-aw`) was found incompatible with static fixtures, it was properly segregated to Track B to prevent benchmark corruption. Reverse-engineering `RepoKeeper`'s internal scanner, mocking GitHub API objects (e.g., checks vs workflow runs in Open Question 1), and freezing Python clocks means we are benchmarking our own fragile adapter harness rather than `RepoKeeper`. If `RepoKeeper` cannot consume static fixtures natively, it belongs in Track B alongside S1 and S3.

### 2. White-Box Code Decomposition vs. Black-Box Benchmark Fidelity
* **Reviewer:** `egm-inventive-catalyst`
* **Severity:** 🟡 Major
* **Affected Scope:** Section 1 (`MockGitHubClient`) & Section 2 (`scripts/s2_repokeeper_runner.py`)
* **Contradiction Identified:** To achieve zero-mutation Track A execution without network access, the proposed design accepts invasive code surgery: it decomposes `RepoKeeper` into isolated internal subroutines (`scan_stale_issues`, `scan_ci_failures`), manually suppresses `publish_stale_issue_candidate`, hand-crafts Python SDK method mocks (`get_issues`, `get_pull_requests`, mapping workflow runs to check runs), and manually reimplements priority sorting and top-10 truncation inside the test harness. This accepts the premise that sandboxing an automated baseline requires reimplementing its pipeline and maintaining fragile in-memory Python SDK signatures, degrading black-box benchmark authenticity.
* **Inventive Pattern Recommendation:** **Intermediary (Catalog Pattern 8) / Extraction (Catalog Pattern 2)**. Extract the isolation boundary from the Python runtime object level to the HTTP transport protocol level. Execute `RepoKeeper` as a black box via its standard CLI entry point or top-level module, redirecting its API endpoint (e.g., `GITHUB_API_URL`) to an ephemeral, local mock HTTP intermediary (e.g., a lightweight `aiohttp` or `pytest-httpserver` fixture). The intermediary serves frozen $T_0$ snapshot payloads for REST/GraphQL queries and safely absorbs/logs mutation attempts, testing `RepoKeeper` end-to-end without dissecting its internal call stack.
* **Secondary Trade-offs:** Requires managing a local mock HTTP server process or socket fixture during test runs, introducing port binding, loopback network orchestration, and snapshot-to-HTTP route mapping logic.

### 3. Metric Rigor vs. Decision Sensitivity (The Compressed Ceiling Bottleneck)
* **Reviewer:** `egm-inventive-catalyst`
* **Severity:** 🟡 Major
* **Affected Scope:** Goal 2, Non-Goals, and Section 4 (`score_evaluator.py` & Decision Rules)
* **Contradiction Identified:** The document correctly identifies that standard Recall and $F_1$ are mathematically capped on large queues (`Delgan/loguru` max $R \le 20.83\%$, $F_1 \le 0.2857$) by the 10-finding brief constraint, depressing the 35-point $F_1$ term to $\le 9.99$ points and compressing system score margins. To respect pre-registration immutability, the design accepts a false compromise: $\text{Recall@10}_{\text{norm}}$ is relegated strictly to an inert secondary diagnostic metric, while the binding decision rule (`Score(S4) >= 1.20 * max(Score(S0..S3))`) remains exclusively bound to the compressed primary score where margins $\le 5$ points are dismissed as uninterpretable noise. This creates an unexamined bottleneck where a briefing system with 100% relevant findings cannot mathematically achieve the 1.20× threshold on large queues.
* **Inventive Pattern Recommendation:** **Segmentation (Catalog Pattern 1) / Dynamics (Catalog Pattern 6)**. Segment the decision logic into a pre-registered hierarchical decision gate rather than treating the secondary metric as a detached reporting artifact. Retain the locked primary Usefulness score as the initial filter (preserving pre-registration invariants), but formalize a pre-registered conditional tie-breaker in Amendment 1: if the primary score margin falls within the Landis & Koch noise band ($\le 5$ points or between 1.00× and 1.19×) due to large-backlog $F_1$ saturation, the decision engine automatically promotes $\text{F1}_{\text{norm}}$ and $\overline{A}$ as the formalized tie-breaking vector to adjudicate Decision 1 vs Decision 2.
* **Secondary Trade-offs:** Requires codifying multi-tier conditional evaluation criteria in Amendment 1 before Day 3 execution, increasing protocol governance and reporting logic.

### 4. System Runtime Clock Drift vs. SDK-Scoped Determinism
* **Reviewer:** `egm-inventive-catalyst`
* **Severity:** 🟡 Major
* **Affected Scope:** Section 1 (`Clock Freezing`) & Section 2 (`scripts/s2_repokeeper_runner.py`)
* **Contradiction Identified:** The design assumes that passing `frozen_time="2026-11-24T08:31:11Z"` to `MockGitHubClient` freezes time for staleness calculations. However, repository triage tools (including `RepoKeeper`) calculate staleness using standard library runtime calls (`datetime.now() - item.updated_at`), not client SDK time methods. The design surrenders to an unexamined disconnect where temporal calculations will evaluate against the host OS clock on Day 3, causing artificial staleness drift across snapshots and invalidating comparability with S0.
* **Inventive Pattern Recommendation:** **Extraction (Catalog Pattern 2) / Preliminary Action (Catalog Pattern 3)**. Extract time control out of the GitHub client mock and enforce it at the process runtime boundary using established time interception (e.g., `freezegun`, `time-machine`, or `libfaketime`). Before executing scanner logic, freeze the runtime environment's system clock to $T_0$, ensuring all `datetime.now()` and `time.time()` invocations across all dependencies evaluate deterministically against the snapshot boundary.
* **Secondary Trade-offs:** Introduces runtime monkey-patching of Python's underlying C-API `datetime` structures, which can cause unexpected interactions with asynchronous event loops or multithreaded logging workers.

### 5. YAGNI & Sequencing Violation in Day 3 Deliverables (`build_blind_packet.py`)
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Detailed Implementation Plan" (Lines 212–216) and Section "Technical Plan" (Lines 146–151)
* **Rationale:** The design creates a new script, `scripts/build_blind_packet.py`, as a Day 3 milestone deliverable. However:
  1. Blinding and adjudication is explicitly a **Day 5 milestone** in the pre-registered roadmap ([docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md#L87)).
  2. The script explicitly lists loading findings from `benchmarks/results/s4/` (Line 147), which is scheduled for development on **Day 4** and does not exist.
  Building a rater blinding utility before the candidate system (S4) has even generated its output briefs violates YAGNI, pollutes Day 3 scope, and creates code that cannot be tested or verified on Day 3.

### 6. Incomplete Generator Scope & Overwrite Regression Risk
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Detailed Implementation Plan" (Lines 182–186) and Section "Goals" (Lines 38–39)
* **Rationale:** The plan specifies manually modifying [benchmarks/ground_truth/ground_truth_report.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/ground_truth_report.md) to reclassify Cohen's $\kappa$ from "substantial" to Landis & Koch (1977) "moderate". However, `ground_truth_report.md` is a generated artifact created by [scripts/prepare_ground_truth.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py#L389-L423). The implementation plan omits `scripts/prepare_ground_truth.py`. Any subsequent execution of `prepare_ground_truth.py` will immediately overwrite `ground_truth_report.md` back to the uncalibrated "Substantial Agreement" label. Architectural changes must update the generator/source of truth, not merely patch generated files.

### 7. Speculative Write Interceptor on Read-Only Scanners
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Technical Plan" (Lines 84–85, 107, 130–131) and Section "Verification Plan" (Lines 224–226)
* **Rationale:** The design proposes an interceptor that logs write attempts to `intercepted_writes.log`, mocks return values for `create_issue_comment`, `create_pull_request_review`, `add_labels`, and `close_issue`, and asserts zero writes for Gate G1. Yet lines 90–91 explicitly state that the runner *only* invokes `scan_stale_issues` and `scan_ci_failures`, and *completely omits* `publish_stale_issue_candidate`. If the runner only calls read-only scanning methods and bypasses the publishing routine entirely, constructing an in-memory mutating interceptor with mock success responses is speculative over-engineering (YAGNI). A simple assertion that publishing functions are not invoked suffices.

### 8. Passive Mocking vs. Active Fail-Fast Circuit Breaker
* **Reviewer:** `egm-inventive-catalyst`
* **Severity:** 🟢 Nit
* **Affected Scope:** Section 1 (`Write Interception & Safety Assertion`)
* **Rationale:** In `MockGitHubClient`, mutating methods intercept write requests, passively log them to `intercepted_writes.log`, and return a mock success object. The runner only verifies zero writes at the conclusion of the run via `assert len(intercepted_writes) == 0`. If an unauthorized write occurs during scanning, corrupted state operates under the assumption of successful mutation and propagates downstream before the failure is registered.
* **Recommendation:** Replace passive mock successes with an active fail-fast circuit breaker raising `ReadOnlyViolationError` immediately upon any mutating call in Track A.

### 9. Invalid Verification Paths & Broken Snapshot Shell Commands
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🟢 Nit
* **Affected Scope:** Section "Verification Plan" (Lines 221–223)
* **Rationale:** The verification command states `sha256sum -c checksums.sha256` with expected filenames `loguru_t0.json`, `typer_t0.json`, `flask_t0.json`. In reality, `checksums.sha256` is located at `benchmarks/snapshots/checksums.sha256`, and the actual hashed filenames are `delgan_loguru_t0.json`, `fastapi_typer_t0.json`, and `pallets_flask_t0.json`. The verification step as written fails immediately.

### 10. Altitude Drop & Script Proliferation
* **Reviewer:** `egm-zoom-out`
* **Severity:** 🟢 Nit
* **Affected Scope:** Section "Technical Plan" (Lines 136–145) and Section "Detailed Implementation Plan" (Lines 208–211)
* **Rationale:** Repeating standard mathematical formulas for $P, R, F_1$ drops into weeds. Metric evaluation should be consolidated rather than spawning isolated scripts prematurely when human adjudication scores are pending.

### 11. Evaluator Cognitive Thrashing vs. Provenance Blindness
* **Reviewer:** `egm-inventive-catalyst`
* **Severity:** 🟢 Nit
* **Affected Scope:** CUJ 2 & Section 5 (`build_blind_packet.py` & Open Question 2)
* **Rationale:** Randomly interleaving candidate cards globally across repositories forces human raters to repeatedly context-switch between three disparate codebases and issue domains.
* **Recommendation:** Segment blind evaluation packets by repository partition, embedding relevant snapshot context directly into candidate cards to eliminate external file lookups while preserving provenance blinding.
