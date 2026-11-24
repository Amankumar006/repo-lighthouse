# Repository File Registry & Tracking Index

This registry tracks **every file** in `repo-lighthouse`, documenting its path, categorization, purpose, read/write permissions for agents, and cryptographic integrity.

**Last Updated:** 2026-11-24 (Updated with Day 2 deliverables)  
**Integrity Policy:** Files marked `LOCKED` must never be modified by agents during benchmark runs.

---

## 📂 File Index Table

| File Path | Category | Status / Access | Description | Primary Component / Role |
| :--- | :--- | :--- | :--- | :--- |
| **`README.md`** | Documentation | `READ-WRITE` | Primary project overview, study objectives, and directory index | Project Navigation |
| **`CHANGELOG.md`** | Tracking | `READ-WRITE` | Keep-a-Changelog release history and upcoming milestones | Project Versioning |
| **`GITLOG.md`** | Tracking | `READ-WRITE` | Detailed commit log, conventions, and version history | Version Control |
| **`EXPERIMENT_TRACKER.md`** | Tracking | `READ-WRITE` | Day 1–5 feasibility study tracker, gates, and scorecards | Experiment Operations |
| **`CONTRIBUTING.md`** | Documentation | `READ-WRITE` | Developer setup, reproducibility guide, and safety rules | Developer Operations |
| **`.gitignore`** | Configuration | `READ-WRITE` | Git exclusions for Python artifacts, venvs, and OS files | Repository Hygiene |
| **`docs/protocol_locked.md`** | Protocol | `LOCKED (READ-ONLY)` | Pre-registered scoring formulas, weights, and decision rules | Benchmark Governance |
| **`docs/Maintainer Brief Feasibility Study Protocol.docx`** | Reference | `LOCKED (READ-ONLY)` | Original feasibility study design document | Reference Research |
| **`docs/Open-Source Agent Series Scope Research and Where to Start.docx`** | Reference | `LOCKED (READ-ONLY)` | Scope analysis, framework saturation, and series strategy | Reference Research |
| **`benchmarks/snapshots/delgan_loguru_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen $T_0$ snapshot (278 inventory, 60 sample) for `Delgan/loguru` | Benchmark Data |
| **`benchmarks/snapshots/fastapi_typer_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen $T_0$ snapshot (73 inventory, 60 sample) for `fastapi/typer` | Benchmark Data |
| **`benchmarks/snapshots/pallets_flask_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen $T_0$ snapshot (23 inventory, 23 sample) for `pallets/flask` | Benchmark Data |
| **`benchmarks/snapshots/checksums.sha256`** | Dataset | `LOCKED (READ-ONLY)` | Official SHA-256 hashes of the three frozen $T_0$ snapshot files | Data Integrity |
| **`benchmarks/snapshots/T0_metadata.json`** | Dataset | `LOCKED (READ-ONLY)` | Master metadata, sampling seeds, and commit references | Data Integrity |
| **`benchmarks/ground_truth/rater_template.md`** | Benchmark | `READ-ONLY` | Template and scoring guidelines for blind independent raters | Ground Truth Evaluation |
| **`benchmarks/ground_truth/rater_1_labels.json`** | Benchmark | `READ-ONLY` | Independent Rater 1 classifications across 143 sampled items | Ground Truth Evaluation |
| **`benchmarks/ground_truth/rater_2_labels.json`** | Benchmark | `READ-ONLY` | Independent Rater 2 classifications across 143 sampled items | Ground Truth Evaluation |
| **`benchmarks/ground_truth/golden_ground_truth.json`** | Benchmark | `LOCKED (READ-ONLY)` | Adjudicated consensus golden ground truth dataset | Ground Truth Evaluation |
| **`benchmarks/ground_truth/ground_truth_report.md`** | Benchmark | `READ-ONLY` | Cohen's Kappa inter-rater reliability report ($\kappa=0.4887 / 0.5217$) | Benchmark Governance |
| **`benchmarks/results/s0/delgan_loguru_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `Delgan/loguru` (8 findings) | Baseline Systems |
| **`benchmarks/results/s0/fastapi_typer_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `fastapi/typer` (10 findings) | Baseline Systems |
| **`benchmarks/results/s0/pallets_flask_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `pallets/flask` (0 findings) | Baseline Systems |
| **`benchmarks/results/s0/execution_metadata.json`** | Evaluation Output | `READ-ONLY` | S0 execution environment, timestamps, and input/output SHA-256 hashes | Baseline Systems |
| **`benchmarks/results/s0/audit_report.md`** | Evaluation Output | `READ-ONLY` | S0 implementation audit (determinism, check status, link validity) | Quality Assurance |
| **`benchmarks/research/gh_aw_audit.md`** | Research Audit | `READ-ONLY` | Inspection of `gh-aw v1.2.2`, trial sandboxing, and `--logical-repo` | Integration Research |
| **`scripts/snapshot_collector.py`** | Tooling | `READ-WRITE` | Deterministic GitHub API collector and stratified sampler | Data Engineering |
| **`scripts/s0_baseline.py`** | Tooling | `READ-WRITE` | Deterministic heuristic rule-based maintainer analyzer (S0) | Baseline Systems |
| **`scripts/prepare_ground_truth.py`** | Tooling | `READ-WRITE` | Ground truth preparation and Cohen's Kappa evaluation tool | Benchmark Tooling |
| **`.agents/README.md`** | Agent Registry | `READ-WRITE` | Overview of the `.agents` registry and tracking mechanisms | Agent Operations |
| **`.agents/FILES.md`** | Agent Registry | `READ-WRITE` | Human-readable index of all files in the repository | Agent Operations |
| **`.agents/manifest.json`** | Agent Registry | `READ-WRITE` | Machine-readable manifest with SHA-256 checksums and permissions | Agent Operations |
| **`.agents/ROLES.md`** | Agent Registry | `READ-WRITE` | Formal definitions of evaluation agents (S0–S4, Raters) | Agent Operations |
| **`.agents/SAFETY_RULES.md`** | Agent Registry | `READ-WRITE` | Operational boundaries, zero-mutation rule, prompt-injection defense | Agent Governance |
