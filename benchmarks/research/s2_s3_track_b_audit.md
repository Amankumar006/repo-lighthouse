# Qualitative Baseline Audit & Blocker Log: S2 (`RepoKeeper`) CLI & S3 (`RepoHeart`)

* **Date:** 2026-11-24
* **Protocol Reference:** [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) (Locked & Amended)
* **Design Reference:** [docs/designs/day_3_protocol_amendments_and_s2_sandbox.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_3_protocol_amendments_and_s2_sandbox.md)
* **Scope:** Track B Qualitative Assessment, Native Execution Barriers, and Mutation Hazards

---

## 1. Executive Summary

The feasibility study protocol designates **Track B** for evaluating candidate tools in their native deployment environments (CLI interactive sessions, GitHub Action workflows, and background assist processes) without artificial adapter scaffolding.

During Day 3 execution, qualitative evaluations were conducted for:
1. **S2 (`RepoKeeper` CLI):** Interactive maintenance assistant (`repokeeper doctor`, `repokeeper patrol`, `release --dry-run`).
2. **S3 (`RepoHeart`):** Autonomous repository lifecycle agent generating pull request reviews, automated issue triaging, and label mutations.

This audit documents why native execution of these tools is incompatible with zero-mutation, snapshot-grounded briefing (Track A) and substantiates the necessity of our adapted sandboxing architecture.

---

## 2. S2 (`RepoKeeper`) Native CLI Audit

### Operational Profile:
- **Primary Interface:** Command-line interface (`repokeeper doctor`, `repokeeper patrol`).
- **Target Workflow:** Continuous maintainer companion that scans local checkouts and remotes for stale items and CI failures.

### Native Execution Barriers for Benchmarking:
1. **Lack of Static Snapshot Ingestion:** In its native CLI distribution, `RepoKeeper` directly instantiates external API clients (`PyGithub` / `httpx`) querying live GitHub endpoints (`api.github.com`). It provides no CLI flags to ingest offline static JSON snapshot files (`*_t0.json`). Running native CLI against live endpoints would violate $T_0$ temporal freeze by fetching state that drifted post-snapshot.
2. **Mandatory Live Authentication:** Native CLI commands fail during initialization if `GITHUB_TOKEN` is unset or lacks repository write scope, precluding execution in air-gapped or tokenless benchmark environments.
3. **Decoupled Adaptation Justification:** To obtain a rigorous numerical comparison without API drift or unauthorized mutations, Day 3 successfully decoupled `scan_stale_issues` and `scan_ci_failures` into $S2_{\text{adapted}}$ using an in-memory `MockGitHubClient`.

---

## 3. S3 (`RepoHeart`) Mirror Execution & Mutation Audit

### Operational Profile:
- **Primary Interface:** Webhook-driven GitHub App / Action executing automated PR triage, code review comments, and label synchronization.
- **Target Workflow:** Autonomous triage bot interacting with contributors on open repositories.

### Operational Blocker & Mutation Risk Log:
1. **Autonomous Mutation Hazard (Gate G1 Violation):** Native `RepoHeart` operations are fundamentally action-oriented rather than report-oriented. During test mirror execution, `RepoHeart` attempts to:
   - Post automated bot comments on pull requests.
   - Automatically apply labels (`stale`, `needs-rebase`, `ci-failing`).
   - Auto-close issues exceeding inactivity limits.
2. **Gate G1 Violation in Native Mode:** On live repositories, running `RepoHeart` uninhibited would immediately fail Gate G1 (which strictly requires **exactly 0 GitHub mutations**).
3. **Inability to Formulate Concise Briefs:** `RepoHeart` emits notifications as distributed individual comments across multiple issues and PRs. It does not synthesize a structured top-10 maintainer brief with consolidated priority ranking, evidence links, and recommended actions.
4. **Track B Segregation Decision:** As pre-registered in Amendment 1, S3 is permanently retained in Track B as a qualitative reference point for autonomous action tools, while numeric Track A scoring evaluates S0, $S2_{\text{adapted}}$, and S4.

---

## 4. Track B Comparative Synthesis

| System | Native Interface | Static Snapshot Ingestion | Zero-Mutation Safety (Gate G1) | Concise Brief Synthesis ($\le 10$ items) | Track Classification |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **S0** (Heuristic) | Python CLI script | Yes (`*_t0.json`) | **PASS** (100% read-only) | Yes (Top 10 ranked) | **Track A** |
| **S1** (`gh-aw`) | GitHub Action Workflow | No (Live API only) | **FAIL in Native** / PASS in trial | No (Workflow run alert) | **Track B** (Qualitative) |
| **S2** (`RepoKeeper`) | Python CLI tool | No (Live API only) | **FAIL in Native** / PASS in $S2_{\text{adapted}}$ | Adapted via harness | **Track A** ($S2_{\text{adapted}}$) & **Track B** |
| **S3** (`RepoHeart`) | GitHub App Bot | No (Live API only) | **FAIL** (Autonomous writes) | No (Scattered comments) | **Track B** (Qualitative) |
| **S4** (`Maintainer Brief`) | Read-Only Briefing Engine | Yes (`*_t0.json` & Live) | **PASS** (Zero writes by design) | Yes (Evidence-grounded brief) | **Track A** & **Track B** |

---

## 5. Conclusion & Protocol Alignment

The findings of this qualitative audit confirm:
1. Autonomous maintenance tools (S1, S3) inherently pose mutation hazards on open source repositories, reinforcing the research motivation for a zero-write, evidence-grounded briefing tool (S4).
2. The $S2_{\text{adapted}}$ harness created on Day 3 is the only viable, scientifically valid method to compare maintainer briefing against established patrol algorithms without compromising snapshot integrity or safety gates.
