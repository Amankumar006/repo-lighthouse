# Git Log & Version History

This document tracks all version-controlled milestones, commit history, and branching conventions for the **Repo-Lighthouse** project.

---

## 📌 Commit History Log

### Commit `40b428c` (Outcome-Based Evaluation Research & Historical Replay Design)
* **Commit:** `40b428c`
* **Date:** 2026-11-25 00:38:56 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(research)`
* **Subject:** add outcome-based evaluation study and historical replay design
* **Files Added/Modified:**
  - `docs/research/outcome_based_evaluation.md`: GitHub API state reconstruction limits, action taxonomy, actor disambiguation, and Nov 24–Dec 8 statistical power analysis.
  - `docs/designs/historical_replay_benchmark.md`: Multi-cutoff historical replay architecture and Proposed Amendment 3.
  - `docs/designs/SITEMAP.md`: Added outcome research and historical replay design entries.

### Commit `64985f0` (Amendment 2 — Synthetic Pilot Disclosure & Day 4 Pause)
* **Commit:** `64985f0`
* **Date:** 2026-11-24 21:57:50 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** ratify Amendment 2, disclose synthetic pilot ground truth, pause Day 4 coding, and establish human relabeling worksheet
* **Files Added/Modified:**
  - `docs/protocol_locked.md`: Ratified Amendment 2 (synthetic pilot disclosure, Day 4 controls, ablations, unified decision trigger).
  - `EXPERIMENT_TRACKER.md`, `benchmarks/ground_truth/ground_truth_report.md`, `scripts/prepare_ground_truth.py`.
  - `benchmarks/ground_truth/human_labeling_worksheet.md` and `.csv`: Blind human relabeling packet (143 items).
  - `docs/designs/day_4_maintainer_brief_architecture.md`: Revised architecture controls.

### Commit `462aa83` (Day 4 Architecture Design)
* **Commit:** `462aa83`
* **Date:** 2026-11-24 20:46:11 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(design)`
* **Subject:** add Day 4 architecture design for Maintainer Brief (S4 prototype)

### Commit `ae4d0e2` (Day 3 Deliverables)
* **Commit:** `ae4d0e2`
* **Date:** 2026-11-24 20:34:13 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day3)`
* **Subject:** implement S2 adapted patrol runner, dual-metric scoring engine, test suite, and Track B audit
* **Files Added/Modified:**
  - `src/repokeeper/__init__.py`, `src/repokeeper/patrol.py`: Adapted RepoKeeper patrol detection module.
  - `scripts/s2_repokeeper_runner.py`: Sandboxed Track A runner (`MockGitHubClient`, `freezegun`, `ReadOnlyViolationError`).
  - `scripts/score_evaluator.py`: Automated dual-metric scoring engine.
  - `tests/test_s2_runner.py`, `tests/test_score_evaluator.py`: Unit & regression tests (8/8 passing).
  - `benchmarks/results/s2/*`: S2 results, metadata, and audit report.
  - `benchmarks/research/s2_s3_track_b_audit.md`: Track B qualitative audit for S2 CLI and S3 RepoHeart.
  - `EXPERIMENT_TRACKER.md`, `CHANGELOG.md`.

### Commit `366115e` (Day 3 Implementation Plan)
* **Commit:** `366115e`
* **Date:** 2026-11-24 19:46:34 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(plan)`
* **Subject:** add Day 3 implementation plan for S2 runner, dual-metric scoring engine, and Track B audit

### Commit `2e023d0` (Day 3 Protocol Amendments & Review)
* **Commit:** `2e023d0`
* **Date:** 2026-11-24 19:36:14 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** apply Day 3 amendments, complete multi-persona review, and finalize S2 sandboxed execution design

### Commit `a6c4a5b` (Day 2 Documentation & Registry Update)
* **Commit:** `a6c4a5b`
* **Date:** 2026-11-24 15:16:56 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs`
* **Subject:** update README, changelog, gitlog, experiment tracker, and .agents registry for Day 2

### Commit `8e2b7ae` (Day 2 Deliverables)
* **Commit:** `8e2b7ae`
* **Date:** 2026-11-24 14:56:47 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day2)`
* **Subject:** audit T0 snapshots, prepare ground truth, execute S0 baseline, and audit gh-aw trial

### Commit `8481f2c` (Day 1 Deliverables)
* **Commit:** `8481f2c`
* **Date:** 2026-11-24 14:05:29 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day1)`
* **Subject:** lock feasibility study protocol, freeze T0 snapshots, and add baseline tooling

---

## 🏷️ Commit Convention Standards

Commit messages follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:
$$\text{<type>(<scope>): <short imperative summary>}$$

### Supported Types
- `feat`: New evaluator capability, benchmark results, or collector tooling.
- `fix`: Bug fix in collection, evaluation, or parsing logic.
- `docs`: Documentation updates, protocol amendments, or tracking updates.
- `test`: Benchmark validations, regression tests, or unit tests.
- `chore`: Repository maintenance and configuration.
