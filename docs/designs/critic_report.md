# Stage 7 Critic Review Report

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Reviewers:** `egm-design` (Hostile Design Critic), `egm-structural` (Document Architect), `egm-style` (Technical Copy Editor)
* **Audit Scope:** `FeatureRange` (Lines 1–177)

---

## Executive Summary

Stage 7 performed an antagonistic critique across system architecture, document structure, and technical copywriting on `FeatureRange` (Lines 1–177). 

The review surfaced 1 Blocker, 11 Major findings, 1 Minor finding, and 6 Nit observations.

Key structural and architectural risks:
1. **Physical Snapshot Schema Discrepancy (Blocker):** `MockGitHubClient` expects root keys `["issues", "pull_requests", "ci_runs"]`, but snapshots actually use `["snapshot_metadata", "repo_details", "recent_commits_on_default_branch", "inventory", "evaluation_sample"]`. Furthermore, serving the full inventory will cause ungrounded False Positives because golden ground truth is strictly labeled for `evaluation_sample` (143 items).
2. **Decision Rule Multiplier vs. Noise Margin Conflict:** Pre-registered 1.20× threshold and 5-point Landis & Koch noise margin contradict in common score bands (e.g., baseline = 20 $\implies 1.20\times = 24$, but $\Delta = 4 \le 5$ points). Must be reconciled to $\text{Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$.
3. **Construct Validity & Synthetic Baseline Scaffolding:** `RepoKeeper` is an autonomous issue/PR lifecycle agent, not a briefing tool. Custom interleaving and ranking in `s2_repokeeper_runner.py` builds an author-crafted hybrid that should be formally designated $S2_{\text{adapted}}$.
4. **Out-of-Order Hierarchy & Disconnected Diagram:** `## Open Questions` precedes CUJs and Technical Architecture; Mermaid graph has a dangling `Publish` node without edges.
5. **Mathematical Precision Calibration:** On `Delgan/loguru`, a 10-finding ceiling with $P=1.0$ caps $35 \cdot F_1$ at $\le 12.07$ points (not $9.99$, which corresponds to S0's 8 findings).

---

## Detailed Findings by Reviewer

### 1. Design & Architecture (`egm-design`)

#### Finding 1.1: Snapshot Schema Mismatch & Ungrounded Inventory Leakage
* **Severity:** 🔴 Blocker
* **Affected Scope:** Lines 77–93 (`Technical Plan §1 & §2`)
* **Finding & Rationale:** Section 7.1 asserts that `MockGitHubClient` parses issues, pull requests, and CI runs from `snapshot["issues"]`, `snapshot["pull_requests"]`, and `snapshot["ci_runs"]`. In reality, [`scripts/snapshot_collector.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/snapshot_collector.py#L304-L308) outputs root keys: `["snapshot_metadata", "repo_details", "recent_commits_on_default_branch", "inventory", "evaluation_sample"]`. Issues and PRs are co-mingled in lists discriminated by `"type": "issue"` vs `"type": "pull_request"`. Moreover, `inventory` items lack comments and checks, and `golden_ground_truth.json` labels **only** the 143 sampled items. If `MockGitHubClient` serves `inventory`, legitimate findings outside the sample will be incorrectly scored as False Positives, artificially depressing S2 precision.
* **Recommendation:** Redesign `MockGitHubClient` to parse the actual snapshot schema, partition items by `type`, and explicitly declare that it serves `evaluation_sample` for strict parity with S0.

#### Finding 1.2: Conflict Between Decision Rule (20% Superiority) and Noise Margin Threshold (5 Points)
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 28, 38, 72–76
* **Finding & Rationale:** The protocol pre-registers that Cohen's $\kappa$ denotes Moderate Agreement with a 5-point noise resolution threshold, but Decision 1 requires $\text{Score}(S4) \ge 1.20 \times \text{Baseline}$. In lower score bands (e.g. baseline = 20.0), a 20% gain requires 24.0 ($\Delta = 4.0 \le 5.0$), triggering Decision 1 despite falling within measurement noise. In higher score bands (e.g. baseline = 32.0), a 5-point gain yields 37.0 (15.6% gain), failing Decision 1 despite clearing the noise threshold.
* **Recommendation:** Formalize reconciliation:
  $$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$

#### Finding 1.3: Construct Validity and Asymmetric Scaffolding of S2 vs S1/S3
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 86–94, 108–115, 156–160
* **Finding & Rationale:** `RepoKeeper` has no native briefing capability; it is an autonomous issue/PR lifecycle daemon. Manually interleaving CI failures with stale issues and truncating to top 10 creates an author-crafted synthetic baseline rather than native RepoKeeper behavior. Furthermore, S1 and S3 remain in Track B, creating experimental asymmetry.
* **Recommendation:** Formally designate the system as $S2_{\text{adapted}}$, document the exact deterministic interleaving algorithm, and clarify that the comparator is $\max(\text{Score}(S0), \text{Score}(S2_{\text{adapted}}))$.

#### Finding 1.4: Metric Disconnect: Locked Primary Formula Retains Known Defect
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 29, 39, 48–50, 135–145
* **Finding & Rationale:** The document proves that $F_1$ is structurally suppressed on large backlogs like `Delgan/loguru`, but retains the locked primary formula unchanged for the binding decision rule. A system identifying 10/10 true positives will still be penalized in the headline decision score solely due to backlog size.
* **Recommendation:** Pre-register an explicit exception clause: if S4 achieves $\text{Recall@10}_{\text{norm}} \ge 0.80$ and clears all safety gates, but misses the 1.20× headline threshold solely due to $F_1$ suppression on Loguru, Decision 1 may be evaluated using $\text{F1}_{\text{norm}}$.

#### Finding 1.5: Incomplete API Emulation, Open Question 1, and Clock Freezing
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 56, 79–85
* **Finding & Rationale:** Open Question 1 acknowledges uncertainty regarding `/check-runs` vs `/actions/runs`. If PyGithub expects model objects and the mock passes dictionaries, unhandled attribute errors will halt execution. Furthermore, `RepoKeeper` calls `datetime.now()` directly, so passing `frozen_time` to the client will not prevent runtime clock drift.
* **Recommendation:** Inspect `RepoKeeper.patrol` source to verify endpoint expectations and specify process-level clock freezing via `freezegun`.

---

### 2. Structural & Layout Architecture (`egm-structural`)

#### Finding 2.1: Out-of-Order Section Placement (`## Open Questions`)
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 54–60 (`## Open Questions`)
* **Discrepancy & Rationale:** `## Open Questions` is placed immediately following `## Non-Goals` and before `## Critical User Journeys` and `## Technical Plan`. Open questions should follow the technical design and alternatives. Furthermore, Question 1 and Question 2 are already resolved later in Technical Plan §1 (Line 82) and §5 (Lines 149–150).
* **Recommendation:** Relocate `## Open Questions` after `## Alternatives Considered` or strike resolved questions.

#### Finding 2.2: Dangling Disconnected Node in Mermaid Diagram
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 97–133 (`### 3. Architecture & Data Flow Diagram`, Line 113)
* **Discrepancy & Rationale:** Node `Publish["publish_stale_issue_candidate: EXCLUDED"]` is declared at line 113, but has no incoming or outgoing edges in lines 124–132, creating a floating detached element in the diagram layout.
* **Recommendation:** Connect `Publish` via a dashed blocked edge to `Guard` or remove the node from the diagram graph.

#### Finding 2.3: Inconsistent List Bullet Marker Syntax
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 3–71, 79–150, 157–174
* **Discrepancy & Rationale:** The document alternates between asterisks (`*`) and hyphens (`-`) across sections.
* **Recommendation:** Standardize uniformly on hyphen (`-`) list bullet syntax throughout the entire document.

#### Finding 2.4: Non-Navigable File References (Link Compliance Gap)
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 11, 64, 86, 88, 135, 146, 147
* **Discrepancy & Rationale:** Internal paths (`docs/protocol_locked.md`, `benchmarks/snapshots/*_t0.json`, `scripts/s2_repokeeper_runner.py`) are rendered as plain inline code without navigable hyperlinks.
* **Recommendation:** Hyperlink all repository artifact paths using standard markdown link syntax.

#### Finding 2.5: Heading Symmetry & Subsection Nomenclature
* **Severity:** 🟢 Nit
* **Affected Scope:** Line 24 (`## The Problem`), Lines 77–150 (`### 1.` through `### 5.`)
* **Discrepancy & Rationale:** `## The Problem` uses an informal definite article prefix; H3 subsections mix class names (`MockGitHubClient`), script paths (`scripts/s2_repokeeper_runner.py`), and conceptual headings.
* **Recommendation:** Rename header to `## Problem Statement` and standardize H3 subsections around functional component modules.

---

### 3. Technical Copywriting & Editorial Calibration (`egm-style`)

#### Finding 3.1: Uncalibrated Mathematical Claim on Recall Ceiling
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 28–29
* **Style Rationale (`CALIBRATE`):** The text asserts that standard recall $\le 20.83\%$ on Loguru *"depresses the $35 \cdot F_1$ term to at most 9.99 points out of 35"*. For 10 true positive findings ($P = 1.0, R = 10/48 \approx 0.2083$), $F_1 = 20/58 \approx 0.3448 \implies 35 \cdot F_1 \approx 12.07\text{ points}$. The 9.99-point value corresponds to an 8-finding output ($R = 8/48 \implies F_1 = 2/7 \implies 35 \cdot (2/7) = 10.0$).
* **Recommendation:** Calibrate the maximum contribution of $35 \cdot F_1$ to $\le 12.07$ points for S4's 10-finding ceiling.

#### Finding 3.2: Inconsistent Evaluation Scope Omission of S2
* **Severity:** 🟡 Major
* **Affected Scope:** Line 41 (`Goals`), Line 57 (`Open Questions`)
* **Style Rationale (`CALIBRATE`):** Line 41 and Line 57 state that actionability and presentation apply to "S0 and S4 outputs", omitting S2. This contradicts Goal 3, CUJ 2, and Section 5 which add S2 to Track A and bundle S2 into the blind adjudication packet.
* **Recommendation:** Calibrate text to read: *"across all S0, S2, and S4 outputs"*.

#### Finding 3.3: Subjective Framing of Baseline S0
* **Severity:** 🟡 Major
* **Affected Scope:** Lines 16, 30, 158
* **Style Rationale (`CALIBRATE`):** S0 is repeatedly referred to as a "naive rule-based heuristic", "simple regex/threshold script", and "trivial script". S0 is an audited baseline pre-registered in the study protocol.
* **Recommendation:** Calibrate to objective engineering terms: "deterministic rule-based heuristic" and "non-AI baseline script".

#### Finding 3.4: Hyperbolic Terminology, Buzzwords, and Stutter
* **Severity:** 🟢 Nit
* **Affected Scope:** Lines 13, 17, 28, 30, 159, 164, 169, 174
* **Style Rationale (`DROP / CALIBRATE`):** Replace "vulnerabilities" with "methodological discrepancies"; replace "unearned default score" with "unverified default score"; drop repetitive "Rejected by author:" stutter in Alternatives Considered.
