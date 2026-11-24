# Git Log & Version History

This document tracks all version-controlled milestones, commit history, and branching conventions for the **Repo-Lighthouse** project.

---

## 📌 Commit History Log

### Commit `e517d59` (Day 3 Deliverables)
* **Commit:** `e517d59`
* **Date:** 2026-11-24 20:34:00 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day3)`
* **Subject:** implement S2 adapted patrol runner, dual-metric scoring engine, test suite, and Track B audit
* **Files Added/Modified:**
  - `src/repokeeper/__init__.py`: Package init for adapted RepoKeeper.
  - `src/repokeeper/patrol.py`: Detection logic (`scan_stale_issues`, `scan_ci_failures`) and uncalled mutation stub.
  - `scripts/s2_repokeeper_runner.py`: Sandboxed runner with `MockGitHubClient`, `freezegun` time freeze, fail-fast circuit breaker, and deterministic tie-breaking.
  - `scripts/score_evaluator.py`: Automated dual-metric scoring engine with safe zero-division handling for low-backlog controls.
  - `tests/test_s2_runner.py`: Unit tests for schema parsing, circuit breaker, clock freezing, and checksum verification.
  - `tests/test_score_evaluator.py`: Unit tests for ground truth matching, zero division, composite usefulness, and S0 baseline reproduction.
  - `benchmarks/results/s2/delgan_loguru_s2.json`: S2 findings for `Delgan/loguru` (10 findings).
  - `benchmarks/results/s2/fastapi_typer_s2.json`: S2 findings for `fastapi/typer` (10 findings).
  - `benchmarks/results/s2/pallets_flask_s2.json`: S2 findings for `pallets/flask` (0 findings).
  - `benchmarks/results/s2/execution_metadata.json`: S2 execution environment details and SHA-256 digests.
  - `benchmarks/results/s2/audit_report.md`: S2 baseline execution audit report.
  - `benchmarks/research/s2_s3_track_b_audit.md`: Qualitative assessment of native CLI barriers and autonomous mutation risks for S2/S3.
  - `EXPERIMENT_TRACKER.md`: Day 3 milestone marked completed, Gate G1 PASS, and retrieval score matrix populated.
  - `CHANGELOG.md`: Logged release 0.3.0.

### Commit `366115e` (Day 3 Implementation Plan)
* **Commit:** `366115e`
* **Date:** 2026-11-24 19:46:33 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(plan)`
* **Subject:** add Day 3 implementation plan for S2 runner, dual-metric scoring engine, and Track B audit

### Commit `2e023d0` (Day 3 Protocol Amendments & Review)
* **Commit:** `2e023d0`
* **Date:** 2026-11-24 19:36:13 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** apply Day 3 amendments, complete multi-persona review, and finalize S2 sandboxed execution design

### Commit `8e2b7ae` (Day 2 Deliverables)
* **Commit:** `8e2b7ae`
* **Date:** 2026-11-24 14:56:47 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day2)`
* **Subject:** audit T0 snapshots, prepare ground truth, execute S0 baseline, and audit gh-aw trial
* **Files Added/Modified (12 files, +6,021 insertions, -6 deletions):**
  - `scripts/s0_baseline.py`: Improved with deterministic tie-breaking and expanded terminal check statuses.
  - `scripts/prepare_ground_truth.py`: Ground truth extraction and Cohen's Kappa calculator.
  - `benchmarks/ground_truth/rater_1_labels.json`: Rater 1 independent blind evaluation (143 items).
  - `benchmarks/ground_truth/rater_2_labels.json`: Rater 2 independent blind evaluation (143 items).
  - `benchmarks/ground_truth/golden_ground_truth.json`: Adjudicated consensus golden dataset.
  - `benchmarks/ground_truth/ground_truth_report.md`: Reliability report ($\kappa = 0.4887$ attention, $\kappa = 0.5217$ priority).
  - `benchmarks/results/s0/delgan_loguru_s0.json`: S0 report for `Delgan/loguru` (8 findings).
  - `benchmarks/results/s0/fastapi_typer_s0.json`: S0 report for `fastapi/typer` (10 findings).
  - `benchmarks/results/s0/pallets_flask_s0.json`: S0 report for `pallets/flask` (0 findings).
  - `benchmarks/results/s0/execution_metadata.json`: S0 execution environment and SHA-256 digests.
  - `benchmarks/results/s0/audit_report.md`: S0 implementation audit and output analysis.
  - `benchmarks/research/gh_aw_audit.md`: `gh-aw` v1.2.2 trial mode and `--logical-repo` audit report.

### Commit `8481f2c` (Day 1 Deliverables)
* **Commit:** `8481f2c`
* **Date:** 2026-11-24 14:05:29 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(day1)`
* **Subject:** lock feasibility study protocol, freeze T0 snapshots, and add baseline tooling
* **Files Added (13 files, +20,484 insertions):**
  - `.gitignore`, `README.md`
  - `benchmarks/snapshots/*_t0.json`, `checksums.sha256`, `T0_metadata.json`
  - `benchmarks/ground_truth/rater_template.md`
  - `docs/protocol_locked.md`, research docx files
  - `scripts/snapshot_collector.py`, `scripts/s0_baseline.py`

---

## 🏷️ Commit Convention Standards

Commit messages follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:
$$\text{<type>(<scope>): <short imperative summary>}$$

### Supported Types
- `feat`: New evaluator capability, benchmark results, or ground truth datasets.
- `fix`: Bug fix in collection, evaluation, or parsing logic.
- `docs`: Documentation updates, protocol revisions, or tracking updates.
- `test`: Benchmark validations, ground truth scoring runs, or unit tests.
- `chore`: Repository maintenance and configuration.
