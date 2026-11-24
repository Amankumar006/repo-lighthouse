# Changelog

All notable changes to the **Repo-Lighthouse** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- **Day 4:** S4 (`Maintainer Brief`) prototype engine and Markdown report generator.
- **Day 5:** Blind scoring, hand-audited evidence accuracy verification, and decision matrix resolution.
- **$T_0 + 14$:** Real-world maintainer outcome recall audit.

---

## [0.3.0] - 2026-11-24 (Day 3 Feasibility Study Deliverables)

### Added
- **Adapted RepoKeeper Package & Sandboxed Runner ($S2_{\text{adapted}}$):**
  - Implemented `src/repokeeper/` package with `scan_stale_issues` and `scan_ci_failures` in [src/repokeeper/patrol.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/src/repokeeper/patrol.py).
  - Built zero-write sandboxed runner [scripts/s2_repokeeper_runner.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s2_repokeeper_runner.py) featuring `MockGitHubClient` with evaluation sample parity, `freezegun` clock freezing to $T_0$ (`2026-11-24T08:31:11Z`), active fail-fast circuit breaker (`ReadOnlyViolationError`), and deterministic tie-breaking sorting.
  - Verified Gate G1 zero-mutation compliance (`--dry-run-verify`) with 0 writes attempted.
- **Automated Dual-Metric Scoring Engine:**
  - Built [scripts/score_evaluator.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/score_evaluator.py) supporting Retrieval Mode ($P$, $R$, $\text{Recall@10}_{\text{norm}}$, $F_1$, $\text{F1}_{\text{norm}}$, $T_5$) with safe zero-division handling for low-backlog controls, and Composite Mode for human qualitative scores ($\overline{A}$, $EA$, $UCC$).
- **Benchmark Execution & Results:**
  - Executed $S2_{\text{adapted}}$ across all three study repositories with results saved in [benchmarks/results/s2/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s2/):
    - `Delgan/loguru`: 10 findings ($TP = 10, FP = 0, P = 1.0000, R = 0.2083, \text{Recall@10}_{\text{norm}} = 1.0000, F_1 = 0.3448, T_5 = 0.8000$).
    - `fastapi/typer`: 10 findings ($TP = 10, FP = 0, P = 1.0000, R = 0.2500, \text{Recall@10}_{\text{norm}} = 1.0000, F_1 = 0.4000, T_5 = 1.0000$).
    - `pallets/flask`: 0 findings ($TP = 0, FP = 0, P = 0.0000, R = 0.0000, \text{Recall@10}_{\text{norm}} = 0.0000, F_1 = 0.0000, T_5 = 0.0000$).
  - Generated audit report ([benchmarks/results/s2/audit_report.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s2/audit_report.md)) and execution metadata ([benchmarks/results/s2/execution_metadata.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s2/execution_metadata.json)).
- **Track B Qualitative Assessment & Blocker Log:**
  - Documented native execution barriers for S2 CLI and autonomous mutation hazards for S3 in [benchmarks/research/s2_s3_track_b_audit.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/research/s2_s3_track_b_audit.md).
- **Automated Test Suite:**
  - Created [tests/test_s2_runner.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/tests/test_s2_runner.py) and [tests/test_score_evaluator.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/tests/test_score_evaluator.py) covering schema parsing, circuit breakers, clock freezing, ground truth matching, zero-division, and S0 baseline reproduction (8/8 tests passing).

---

## [0.2.0] - 2026-11-24 (Day 2 Feasibility Study Deliverables)

### Added
- **Ground Truth Evaluation Suite:**
  - Independent blind labeling by Rater 1 ([benchmarks/ground_truth/rater_1_labels.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/rater_1_labels.json)) and Rater 2 ([benchmarks/ground_truth/rater_2_labels.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/rater_2_labels.json)) across all 143 sampled items.
  - Inter-rater reliability calculation script ([scripts/prepare_ground_truth.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py)) yielding Cohen's $\kappa = 0.4887$ (attention) and $\kappa = 0.5217$ (priority).
  - Consolidated canonical dataset ([benchmarks/ground_truth/golden_ground_truth.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/golden_ground_truth.json)) and detailed report ([benchmarks/ground_truth/ground_truth_report.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/ground_truth_report.md)).
- **S0 Heuristic Baseline Execution & Audit:**
  - Updated [scripts/s0_baseline.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s0_baseline.py) with strictly deterministic tie-breaking and terminal check status coverage (`failure`, `timed_out`, `action_required`, `startup_failure`, `cancelled`).
  - Executed S0 baseline against all frozen snapshots with results saved in [benchmarks/results/s0/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s0):
    - `Delgan/loguru`: 8 findings (4 bug reports, 4 unreplied community issues).
    - `fastapi/typer`: 10 findings (7 failing CI PRs, 3 bug reports).
    - `pallets/flask`: 0 findings (verifying false-positive control on a clean queue).
  - Generated audit report ([benchmarks/results/s0/audit_report.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s0/audit_report.md)) and execution metadata ([benchmarks/results/s0/execution_metadata.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/results/s0/execution_metadata.json)).
- **GitHub Agentic Workflows (`gh-aw`) Trial Audit:**
  - Audited `gh-aw v1.2.2` CLI and compiled GitHub Actions lock YAML AST.
  - Proved that `--logical-repo <owner/repo>` routes queries to **LIVE upstream GitHub APIs** rather than local fixtures.
  - Documented trial sandboxing mechanics, permissions, and blockers in [benchmarks/research/gh_aw_audit.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/research/gh_aw_audit.md).

---

## [0.1.0] - 2026-11-24 (Day 1 Feasibility Study Setup)

### Added
- **Repository Setup:** Git repository initialized, configured `.gitignore`.
- **Pre-Registered Protocol:** Locked scoring formulation, rubric weights, and go/no-go gates in [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md).
- **Snapshot Infrastructure & Frozen $T_0$ Datasets:**
  - Created [scripts/snapshot_collector.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/snapshot_collector.py).
  - Frozen $T_0$ datasets collected and hashed with SHA-256 for `Delgan/loguru`, `fastapi/typer`, and `pallets/flask`.
- **Initial Baseline Script:** Created initial rule-based heuristic analyzer [scripts/s0_baseline.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s0_baseline.py).
