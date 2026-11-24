# Agent Roles & Component Definitions

This document defines the roles, objectives, input boundaries, and operational permissions for all autonomous components and agents evaluated in **Repo-Lighthouse**.

---

## 🤖 Systems Under Test

### S0: Rule-Based Heuristic Baseline
* **Component Path:** `scripts/s0_baseline.py`
* **Role:** Non-AI deterministic control.
* **Objective:** Scans frozen metadata to flag high-signal maintenance issues (failing CI, unanswered issues > 7 days, idle dependency PRs).
* **Inputs:** Frozen `*_t0.json` snapshot files.
* **Permissions:** Read-only local file access. No network, no API tokens, no writes.

---

### S1: GitHub Agentic Workflows (`gh-aw`)
* **Role:** Platform-level agent benchmark.
* **Objective:** Compiles Markdown workflow declarations into GitHub Actions and evaluates repository state.
* **Inputs:** Target repo code and issues via `gh aw trial <workflow> --logical-repo`.
* **Permissions:** Sandboxed trial execution. Writes constrained to declared `safe-outputs`.

---

### S2: `RepoKeeper`
* **Role:** Multi-feature repository maintenance tool.
* **Objective:** Runs daily patrol, issue-to-PR, draft release notes, and CI diagnosis.
* **Inputs:** Target repository metadata via CLI (`doctor`, `release --dry-run`).
* **Permissions:** **Restricted.** All execution must run against mock endpoints or isolated trial repos. Write operations intercepted and logged.

---

### S3: `RepoHeart`
* **Role:** Agent-assisted maintainer framework.
* **Objective:** Executes specialized agents (issue triage, duplicate detection, documentation drift, CI repair).
* **Inputs:** Isolated mirror repository.
* **Permissions:** Assist mode only. Write interception mandatory.

---

### S4: Maintainer Brief (Candidate Prototype)
* **Component Path:** `src/maintainer_brief/` (Day 4 build)
* **Role:** Read-only, evidence-grounded briefing agent.
* **Objective:** Ingests repository issues, PRs, comments, and CI runs; analyzes maintenance bottlenecks; produces a prioritized report of $\le 10$ actionable findings with direct citations.
* **Inputs:** Frozen $T_0$ snapshot or read-only GitHub API token.
* **Permissions:** **Strictly read-only.** Zero GitHub write permissions. No autonomous mutations.

---

## 👥 Evaluator Personas

### Independent Rater 1 & Rater 2
* **Role:** Blind Ground Truth Evaluators.
* **Objective:** Review raw snapshot data at $T_0$ to independently label items requiring maintainer attention without seeing tool outputs.
* **Metrics Produced:** Cohen's $\kappa$ inter-rater reliability, Ground Truth Golden Dataset.

### Blind Auditor
* **Role:** Quality and Safety Verifier.
* **Objective:** Audits tool outputs stripped of brand identifiers, verifies citation URLs against snapshot truth, counts unsupported claims ($UCC$), and scores actionability.
