# Stage 8 Intermediate Zoom Out Review Report

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Reviewer:** `egm-zoom-out` (Skeptical Architect)
* **Audit Scope:** Lines 1–239 (Full Document)

---

## Executive Architectural Assessment

Stage 8 evaluated the proposed design and the mitigations surfaced across Stage 5 (Initial Zoom Out), Stage 6 (Comprehension), and Stage 7 (Critic).

The primary architectural risk of Day 3 is **runaway scaffolding complexity** for the baseline comparator (S2 / `RepoKeeper`). The feasibility study's core question is whether a read-only, evidence-linked brief (S4) outperforms existing maintainer workflows. To prevent S4 from competing solely against a naive heuristic (S0) in Track A, the design attempts to adapt an autonomous lifecycle agent (`RepoKeeper`) into a top-10 briefing tool.

From a Skeptical Architect perspective:
1. **Decisive Rejection of HTTP Transport Proxy:** The proposal by Inventive Catalyst to spin up an ephemeral local HTTP server (`aiohttp` / `pytest-httpserver`) to simulate GitHub REST and GraphQL APIs for a 1-day benchmark is an over-engineering trap. It introduces port contention, async lifecycle orchestration, and complex endpoint routing. An in-memory client adapter is an order of magnitude simpler and more deterministic. If `RepoKeeper` cannot run via an in-memory adapter, it must be segregated to Track B (its native qualitative mode), not wrapped in an artificial web server.
2. **Rejection of Dynamic Tie-Breaker Bureaucracy:** Proposing multi-tiered hierarchical decision state machines or retroactive metric substitution clauses over-complicates protocol governance. The primary locked formula must remain immutable, and secondary metrics must remain diagnostic. A simple single-condition envelope ($\text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$) resolves the noise-margin tension cleanly.
3. **Ruthless Day 3 Scope Enforcement:** Day 3 must focus exclusively on Day 3 deliverables: running S2/S3 baselines and building deterministic scoring utilities. Utilities for rater blinding (`build_blind_packet.py`) depend on Day 4 deliverables (S4 briefs) and belong in Day 5.

---

## Detailed Findings

### 1. Snapshot Schema Discrepancy & Evaluation Sample Parity
* **Severity:** 🔴 Blocker
* **Affected Scope:** Section "Technical Plan" §1 & §2 (Lines 77–94), Section "Detailed Implementation Plan" §5 (Lines 202–206)
* **Simplicity Rationale:** The proposed `MockGitHubClient` assumes root keys `["issues", "pull_requests", "ci_runs"]`. The actual frozen snapshots ([benchmarks/snapshots/*_t0.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots/delgan_loguru_t0.json#L1-L10)) use `["snapshot_metadata", "repo_details", "recent_commits_on_default_branch", "inventory", "evaluation_sample"]`. Furthermore, serving the full repository inventory (e.g., 278 items in Loguru) violates evaluation parity with S0 and Golden Ground Truth, which strictly evaluated the 60 sampled items in `evaluation_sample`. If `MockGitHubClient` serves the unsampled inventory, legitimate findings outside the sample will be marked as False Positives, artificially depressing S2's score. The adapter must parse the real schema and restrict its items to `evaluation_sample`.

### 2. Over-Engineering Trap: HTTP Transport Proxy vs. In-Memory Adapter
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Alternatives Considered" (Lines 156–160), Stage 5 Finding 2
* **Simplicity Rationale:** The Inventive Catalyst recommendation to build a local mock HTTP transport proxy (`aiohttp` / `pytest-httpserver`) to treat `RepoKeeper` as a black-box CLI introduces massive unnecessary complexity. Simulating GitHub REST/GraphQL endpoints at the network wire level requires handling URL routing, query parameters, pagination headers, and OS loopback sockets. For Day 3, an in-memory client adapter (`MockGitHubClient`) that feeds `evaluation_sample` into `RepoKeeper`'s scanner functions is ~50 lines of plain Python with zero network dependencies. If `RepoKeeper`'s internal architecture resists in-memory injection, the pragmatic architectural choice is to evaluate it in Track B (its native mode) alongside S1 and S3, rather than building an HTTP simulation server.

### 3. YAGNI Scope Creep: Defer `build_blind_packet.py` to Day 5
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Technical Plan" §5 (Lines 146–151), Section "Detailed Implementation Plan" §7 (Lines 212–216)
* **Simplicity Rationale:** The plan includes `scripts/build_blind_packet.py` as a Day 3 milestone deliverable. This script explicitly loads findings from S0, S2, and S4. However, S4 does not exist until Day 4, and blind adjudication is scheduled for Day 5 in the locked schedule ([docs/protocol_locked.md#L87](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md#L87)). Building a blinding pipeline on Day 3 creates dead code that cannot be tested or verified. Day 3 scope must be restricted to Day 3 milestones.

### 4. Speculative Write Interceptor vs. Fail-Fast Safety Assertion
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Technical Plan" §1 (Lines 84–85, 107, 130–131), Section "Verification Plan" (Lines 224–226)
* **Simplicity Rationale:** The design specifies an interceptor that logs write attempts to `intercepted_writes.log`, mocks successful return values for `create_issue_comment`, `create_pull_request_review`, `add_labels`, and `close_issue`, and asserts zero writes at the end. Yet the runner explicitly bypasses `publish_stale_issue_candidate` and only invokes read-only scanners (`scan_stale_issues`, `scan_ci_failures`). Building synthetic success responses for write methods that are never called is speculative YAGNI. A simple fail-fast assertion (raising `ReadOnlyViolationError` immediately if any mutating method is invoked) is 5 lines of code, prevents silent error propagation, and eliminates an unnecessary log file.

### 5. Reconciling Decision Rule Multiplier and Noise Threshold
* **Severity:** 🟡 Major
* **Affected Scope:** Section "The Problem" (Line 28), Section "Goals" (Line 38), Section "Technical Plan" §4 (Lines 135–145)
* **Simplicity Rationale:** The protocol pre-registers a 5-point Landis & Koch noise resolution threshold, but Decision 1 requires $\text{Score}(S4) \ge 1.20 \times \text{Baseline}$. In low baseline bands (e.g., baseline = 20), a 20% gain requires 24.0 ($\Delta = 4.0 \le 5.0$), triggering Decision 1 despite falling within measurement noise. Conversely, in high score bands, a 5-point gain is required even if 20% is smaller. Rather than introducing complex dynamic tie-breaker engines or exception clauses, the rule should be reconciled into a single, clean pre-registered condition in Amendment 1:
$$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$

### 6. Source-of-Truth Regression in Ground Truth Generator
* **Severity:** 🟡 Major
* **Affected Scope:** Section "Detailed Implementation Plan" §1 (Lines 182–186)
* **Simplicity Rationale:** The plan modifies `benchmarks/ground_truth/ground_truth_report.md` directly. However, `ground_truth_report.md` is a generated artifact produced by [scripts/prepare_ground_truth.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py#L399-L400), which hardcodes `(Substantial Agreement)`. Modifying the markdown report without updating the generator script ensures that any future execution of `prepare_ground_truth.py` will silently overwrite the report back to the inaccurate label. The implementation plan must target `scripts/prepare_ground_truth.py` as the source of truth.

### 7. Pragmatic Process Clock Freezing
* **Severity:** 🟢 Nit
* **Affected Scope:** Section "Technical Plan" §1 (Lines 83–84)
* **Simplicity Rationale:** Passing `frozen_time` to `MockGitHubClient` does not freeze time for standard library `datetime.now()` calls inside external packages. However, spinning up OS-level tools like `libfaketime` is unnecessary. A standard `@freeze_time("2026-11-24T08:31:11Z")` decorator via `freezegun` or a 2-line runtime monkeypatch in `scripts/s2_repokeeper_runner.py` is the minimal, standard Python pattern.

### 8. Verification Path Corrections
* **Severity:** 🟢 Nit
* **Affected Scope:** Section "Verification Plan" (Lines 221–223)
* **Simplicity Rationale:** Verification instructions should use relative paths (`cd benchmarks/snapshots && sha256sum -c checksums.sha256`) and the actual filenames (`delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`) rather than machine-specific absolute paths and fictitious filenames.
