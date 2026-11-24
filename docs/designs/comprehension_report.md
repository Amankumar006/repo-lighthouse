# Stage 6 Comprehension Test Report

* **Target File:** [day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Date:** 2026-11-24
* **Reviewer:** `egm-comprehension` (Naive Reader)
* **Audit Scope:** `FeatureRange` (Lines 1–177) & `DetailedRange` (Lines 178–239)

---

## What this proposes
The document proposes methodological corrections, diagnostic metric additions, and a sandboxed execution harness for Day 3 of the Maintainer Brief Feasibility Study. It introduces Normalized Recall ($\text{Recall@10}_{\text{norm}}$) and Normalized F1 ($\text{F1}_{\text{norm}}$) as pre-registered secondary metrics to eliminate an artificial scoring ceiling on repositories with large backlogs caused by a 10-finding brief cap. To prevent the candidate tool (S4) from competing solely against a trivial heuristic script (S0) in Track A, it specifies an in-memory mock GitHub client (`MockGitHubClient`) with frozen snapshot time ($T_0$) to run `RepoKeeper` (S2) under strict zero-mutation isolation. Additionally, it establishes a randomized, provenance-stripped blind adjudication process for human raters scoring Evidence Accuracy ($EA$) and Actionability ($\overline{A}$), recalibrates Cohen's $\kappa$ agreement interpretation to "Moderate" with a 5-point noise resolution threshold, and reclassifies `pallets/flask` as a low-backlog control.

## How the existing system works, per this document
The feasibility study evaluates whether an evidence-grounded, zero-mutation briefing tool (S4) outperforms existing GitHub maintenance tools using frozen snapshot datasets ($T_0$) and a pre-registered composite Usefulness score formula. In the Day 2 protocol, external tools S2 (`RepoKeeper`) and S3 (`RepoHeart`) were relegated exclusively to qualitative evaluation (Track B) because their native patrol modes publish mutating comments and labels to repositories, leaving S4 to compete quantitatively in Track A only against S0 (a 120-line heuristic script). Furthermore, the existing evaluation mathematically capped recall at $\le 20.83\%$ on large repositories like `Delgan/loguru` due to the 10-finding brief limit, conflated syntactic URL reachability with semantic evidence substantiation, credited S0 with an unearned default Actionability score of 1.0, and mischaracterized `pallets/flask` as a clean zero-positive control despite 4 ground-truth items.

---

## Comprehension Findings

### 1. Missing Resolution for S3 (`RepoHeart`) and Complete Absence of S1
* **Severity:** 🟡 Major
* **Affected Scope:** Overview (Line 16), The Problem (Line 30), Alternatives Considered (Lines 156–160)
* **Discrepancy Description & Rationale:** The document introduces system identifiers S0, S2, S3, and S4. S1 is never mentioned or defined, leaving a reader unsure if a system was omitted or renamed. More critically, S3 (`RepoHeart`) is repeatedly grouped with S2 (`RepoKeeper`) when framing the core problem ("Confining `RepoKeeper` (S2) and `RepoHeart` (S3) to Track B", Lines 16, 30, 156), and Alternative A discusses restricting both tools to Track B. However, the technical implementation plans only resolve S2 by creating `scripts/s2_repokeeper_runner.py`. The document never specifies what happens to S3 (`RepoHeart`): is it remaining in Track B, deferred, or dropped from the study? A newcomer cannot determine S3's status or role in Day 3.

### 2. Undefined Evaluation Tracks ("Track A" vs. "Track B")
* **Severity:** 🟡 Major
* **Affected Scope:** Overview (Lines 16, 20), The Problem (Line 30), Goals (Line 40), Alternatives Considered (Lines 156–158)
* **Discrepancy Description & Rationale:** The document pivots on moving S2 from "Track B" to "Track A" ("run RepoKeeper in Track A with zero repository mutations", Line 20; "Track B (Native CLI / Assist Mode Only)", Line 156). However, neither Track A nor Track B is explicitly defined, linked, or contrasted with operational criteria. While a reader can infer that Track A represents quantitative scoring against frozen snapshots and Track B represents qualitative CLI interaction, the formal boundaries and requirements of these two tracks are never stated in this document.

### 3. Undefined Metric Terms in Usefulness Formula ($T_5$ and $UCC$)
* **Severity:** 🟡 Major
* **Affected Scope:** The Problem (Line 29), Detailed Implementation Plan (Line 209)
* **Discrepancy Description & Rationale:** Line 29 cites the pre-registered Usefulness formula: $35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot (\overline{A}/2) + 20 \cdot EA - 10 \cdot UCC$. While $F_1$, $\overline{A}$, and $EA$ are explained in subsequent sections, $T_5$ and $UCC$ are neither defined where introduced nor mathematically specified. Line 209 names them as "Top-5 Hit Rate ($T_5$)" and "Unsupported Critical Claims ($UCC$)", but does not provide their formula, scoring scale, or criteria. It is unstated whether $T_5$ is precision among the brief's top 5 findings or ground-truth recall of top-5 items, and whether $UCC$ is a raw count, an error rate, or a boolean deduction.

### 4. Undefined Gate Framework (Gate G1, Gate G2, Gate G3)
* **Severity:** 🟡 Major
* **Affected Scope:** CUJ 1 (Line 66), Technical Plan (Lines 84, 107), Alternatives Considered (Line 169), Detailed Implementation Plan (Lines 199, 204), Verification Plan (Lines 224–226)
* **Discrepancy Description & Rationale:** The text enforces compliance with "Gate G1" (zero HTTP write requests) and "Gate G3" ($EA \ge 95\%$), and refers to a project "Gate Tracker" (Line 199). However, the gate taxonomy is never defined or linked to external documentation. A reader does not know what other gates exist (e.g., Gate G2), what criteria govern them, or the formal consequences of failing a gate.

### 5. Source Code Location and Packaging of `RepoKeeper` Unstated
* **Severity:** 🟡 Major
* **Affected Scope:** Technical Plan (Lines 78–94), Open Questions (Line 56), Detailed Implementation Plan (Lines 202–206)
* **Discrepancy Description & Rationale:** The plan specifies writing `scripts/s2_repokeeper_runner.py` to invoke `RepoKeeper`'s `scan_stale_issues` and `scan_ci_failures`. However, the document never states where `RepoKeeper` is located or how it is packaged (e.g., a local repository directory, git submodule, installed pip package, or external tool). Furthermore, Open Question 1 (Line 56) notes uncertainty about whether `RepoKeeper` calls the Checks API or Workflow Runs API, but without knowing where `RepoKeeper` resides, an engineer cannot inspect its source code to answer the question or implement the runner.

### 6. Ambiguity in Precision ($P$) Truncation and Actionability ($\overline{A}$) Aggregation
* **Severity:** 🟢 Nit
* **Affected Scope:** Technical Plan Section 4 (Lines 135–145), CUJ 2 (Line 71)
* **Discrepancy Description & Rationale:** In Section 4, the formulas for $F_1$ and $\text{F1}_{\text{norm}}$ rely on Precision ($P$), but the document does not specify whether $P$ is calculated over the raw findings or truncated to the top 10 (Line 93 specifies truncation to top 10 for primary brief comparison). Similarly, Actionability is scored per finding on a 0/1/2 rubric (Line 71), and represented as $\overline{A}$ in the formula (Line 29), but the document does not explicitly state that $\overline{A}$ is the arithmetic mean across the 10 findings.

### 7. Machine-Specific Absolute Path in Verification Plan
* **Severity:** 🟢 Nit
* **Affected Scope:** Verification Plan (Line 222)
* **Discrepancy Description & Rationale:** Line 222 instructs: `cd /Users/amankumar/Aman/Agents/repo-lighthouse && sha256sum -c checksums.sha256`. Using an author-specific local absolute path instead of a relative path or repository root variable impairs portability for other team members running the verification commands.

### 8. Unstated Lifecycle Milestone Terminology ("Day 2", "Day 3", "Day 4")
* **Severity:** 🟢 Nit
* **Affected Scope:** Overview (Lines 11–13), Non-Goals (Line 50)
* **Discrepancy Description & Rationale:** The document frames its operational scope around "Day 2 review", "Day 3 execution", and "Day 4 Premature Execution". It is not stated whether "Day" represents literal 24-hour calendar days, phased sprint milestones, or experiment iterations, as no project roadmap or protocol schedule is linked.
