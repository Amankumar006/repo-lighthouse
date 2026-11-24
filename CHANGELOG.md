# Changelog

All notable changes to the **Repo-Lighthouse** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- **Day 3:** S2 (`RepoKeeper`) execution in mock / dry-run mode with write interception.
- **Day 3:** S3 (`RepoHeart`) sandboxed execution on isolated mirror repo with write logging.
- **Day 4:** S4 (`Maintainer Brief`) prototype engine and Markdown report generator.
- **Day 5:** Blind scoring, hand-audited evidence accuracy verification, and decision matrix resolution.
- **$T_0 + 14$:** Real-world maintainer outcome recall audit.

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
