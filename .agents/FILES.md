# Repository File Registry & Tracking Index

This registry tracks all `264` non-self git-tracked files in `.agents/manifest.json` (`89` core files + `175` raw API response archives, excluding `manifest.json` itself to avoid a self-hash paradox), documenting path, categorization, purpose, read/write permissions for agents, and cryptographic integrity.

**Last Updated:** 2026-11-28 (Synchronized post-hardening across all `264` non-self git-tracked files and `34/34` pytest suite)  
**Integrity Policy:** Files marked `LOCKED` must never be modified by agents during benchmark runs.

---

## 📂 File Index Table

| File Path | Category | Status / Access | Description | Primary Component / Role |
| :--- | :--- | :--- | :--- | :--- |
| **`README.md`** | Documentation | `READ-WRITE` | Primary project overview, Phase 2 status, and directory index | Project Navigation |
| **`GEMINI.md`** | Governance | `READ-ONLY` | Workspace isolation rule restricting agents strictly to `repo-lighthouse` and clean-room OSS work | Workspace Isolation |
| **`LICENSE`** | Governance | `READ-ONLY` | MIT open-source software license | Repository Licensing |
| **`CHANGELOG.md`** | Tracking | `READ-WRITE` | Keep-a-Changelog release history (`0.1.0`–`1.0.0` + `[Unreleased]`) and roadmap | Project Versioning |
| **`GITLOG.md`** | Tracking | `READ-WRITE` | Detailed commit log, conventions, and verified SHA history | Version Control |
| **`EXPERIMENT_TRACKER.md`** | Tracking | `READ-WRITE` | Feasibility study roadmap, gate matrix, Amendment 3 rule, and Phase 1 archive | Experiment Operations |
| **`CONTRIBUTING.md`** | Documentation | `READ-WRITE` | Developer setup, reproducibility guide, and safety rules | Developer Operations |
| **`.gitignore`** | Configuration | `READ-WRITE` | Git exclusions for Python/tool caches, venvs, local artifacts (`book/`, `scratch/`), secrets, and replay blobs | Repository Hygiene |
| **`docs/protocol_locked.md`** | Protocol | `LOCKED (READ-ONLY)` | Pre-registered protocol including Amendments 1–7 (`§§1–9` + `A1–A3` permanently frozen; operational `A4–A7`) | Benchmark Governance |
| **`docs/Maintainer Brief Feasibility Study Protocol.docx`** | Reference | `LOCKED (READ-ONLY)` | Original feasibility study design document | Reference Research |
| **`docs/Open-Source Agent Series Scope Research and Where to Start.docx`** | Reference | `LOCKED (READ-ONLY)` | Scope analysis, framework saturation, and series strategy | Reference Research |
| **`docs/research/outcome_based_evaluation.md`** | Research | `READ-WRITE` | Empirical GitHub API reconstruction & 90-day maintainer activity audit | Outcome Methodology |
| **`docs/research/agent2_landscape_audit.md`** | Research | `READ-WRITE` | Clean-room Agent 2 competitor scan, saturation filters, and shortlisted feasibility directions | Agent 2 Discovery |
| **`docs/designs/SITEMAP.md`** | Design Index | `READ-WRITE` | Index of architecture specifications, review reports, and research docs | Design Governance |
| **`docs/designs/historical_replay_benchmark.md`** | Design Spec | `LOCKED (PRE-CODE)` | Approved historical replay architecture & Amendment 3 specification | Phase 2 Design |
| **`docs/designs/day_4_maintainer_brief_architecture.md`** | Design Spec | `READ-ONLY` | Day 4 architecture design for `S4` prototype (model superseded by Amendments 3–7) | S4 Design Reference |
| **`docs/designs/day_3_protocol_amendments_and_s2_sandbox.md`** | Design Spec | `READ-ONLY` | Pre-Day 3 Amendment 1 and S2 Track A sandbox design | Day 3 Design Reference |
| **`docs/designs/day_3_implementation_plan.md`** | Design Plan | `READ-ONLY` | Step-by-step Day 3 implementation plan | Day 3 Plan Reference |
| **`docs/designs/consolidated_review_report.md`** | Review Report | `READ-ONLY` | Multi-persona Goldfish consolidated review report | Architecture Audit |
| **`docs/designs/zoom_out_report.md`** | Review Report | `READ-ONLY` | Stage 5 high-altitude simplicity & TRIZ audit | Architecture Audit |
| **`docs/designs/comprehension_report.md`** | Review Report | `READ-ONLY` | Stage 6 naive-reader comprehension audit | Architecture Audit |
| **`docs/designs/critic_report.md`** | Review Report | `READ-ONLY` | Stage 7 hostile design & editorial review | Architecture Audit |
| **`docs/designs/intermediate_zoom_out_report.md`** | Review Report | `READ-ONLY` | Stage 8 re-grounding architecture check | Architecture Audit |
| **`docs/designs/implementation_readiness_report.md`** | Review Report | `READ-ONLY` | Stage 9 tech-lead implementation readiness audit | Architecture Audit |
| **`benchmarks/snapshots/delgan_loguru_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen Nov 24 $T_0$ snapshot (278 inventory, 60 sample) for `Delgan/loguru` | Benchmark Data |
| **`benchmarks/snapshots/fastapi_typer_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen Nov 24 $T_0$ snapshot (73 inventory, 60 sample) for `fastapi/typer` | Benchmark Data |
| **`benchmarks/snapshots/pallets_flask_t0.json`** | Dataset | `LOCKED (READ-ONLY)` | Frozen Nov 24 $T_0$ snapshot (23 inventory, 23 sample) for `pallets/flask` | Benchmark Data |
| **`benchmarks/snapshots/checksums.sha256`** | Dataset | `LOCKED (READ-ONLY)` | Official SHA-256 hashes of the three frozen Nov 24 snapshot files | Data Integrity |
| **`benchmarks/snapshots/T0_metadata.json`** | Dataset | `LOCKED (READ-ONLY)` | Master metadata, sampling seeds, and commit references | Data Integrity |
| **`benchmarks/corpus_intake.json`** | Corpus Lock | `LOCKED (READ-ONLY)` | Pre-collector $T_{\text{dev}}$-screened locked 10-repository corpus ($M=10 \ge 8$) | Corpus Governance |
| **`benchmarks/ground_truth/rater_template.md`** | Regression Suite | `READ-ONLY` | Template and scoring guidelines for blind independent raters | Regression Archive |
| **`benchmarks/ground_truth/rater_1_labels.json`** | Regression Suite | `READ-ONLY` | Synthetic pilot Rater 1 classifications across 143 sampled items | Regression Archive |
| **`benchmarks/ground_truth/rater_2_labels.json`** | Regression Suite | `READ-ONLY` | Synthetic pilot Rater 2 classifications across 143 sampled items | Regression Archive |
| **`benchmarks/ground_truth/golden_ground_truth.json`** | Regression Suite | `LOCKED (READ-ONLY)` | Phase 1 synthetic regression dataset (reclassified per Amendment 2/3) | Regression Archive |
| **`benchmarks/ground_truth/ground_truth_report.md`** | Regression Suite | `READ-ONLY` | Synthetic pilot Cohen's $\kappa$ report ($\kappa=0.4887 / 0.5217$) | Regression Archive |
| **`benchmarks/ground_truth/human_labeling_worksheet.md`** | Worksheet | `READ-ONLY` | Blind human labeling packet (markdown) for 143 Nov 24 items | Human Calibration |
| **`benchmarks/ground_truth/human_labeling_worksheet.csv`** | Worksheet | `READ-ONLY` | Blind human labeling packet (CSV) for 143 Nov 24 items | Human Calibration |
| **`benchmarks/results/s0/delgan_loguru_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `Delgan/loguru` (8 findings) | Baseline Systems |
| **`benchmarks/results/s0/fastapi_typer_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `fastapi/typer` (10 findings) | Baseline Systems |
| **`benchmarks/results/s0/pallets_flask_s0.json`** | Evaluation Output | `READ-ONLY` | S0 heuristic baseline report for `pallets/flask` (0 findings) | Baseline Systems |
| **`benchmarks/results/s0/execution_metadata.json`** | Evaluation Output | `READ-ONLY` | S0 execution environment, timestamps, and input/output SHA-256 hashes | Baseline Systems |
| **`benchmarks/results/s0/audit_report.md`** | Evaluation Output | `READ-ONLY` | S0 implementation audit (determinism, check status, link validity) | Quality Assurance |
| **`benchmarks/results/s2/delgan_loguru_s2.json`** | Evaluation Output | `READ-ONLY` | $S2_{\text{adapted}}$ report for `Delgan/loguru` (10 findings) | Baseline Systems |
| **`benchmarks/results/s2/fastapi_typer_s2.json`** | Evaluation Output | `READ-ONLY` | $S2_{\text{adapted}}$ report for `fastapi/typer` (10 findings) | Baseline Systems |
| **`benchmarks/results/s2/pallets_flask_s2.json`** | Evaluation Output | `READ-ONLY` | $S2_{\text{adapted}}$ report for `pallets/flask` (0 findings) | Baseline Systems |
| **`benchmarks/results/s2/execution_metadata.json`** | Evaluation Output | `READ-ONLY` | $S2_{\text{adapted}}$ execution environment, clock pin, and SHA-256 hashes | Baseline Systems |
| **`benchmarks/results/s2/audit_report.md`** | Evaluation Output | `READ-ONLY` | $S2_{\text{adapted}}$ implementation & zero-write audit report | Quality Assurance |
| **`benchmarks/research/gh_aw_audit.md`** | Research Audit | `READ-ONLY` | Inspection of `gh-aw v1.2.2`, trial sandboxing, and `--logical-repo` | Track B Research |
| **`benchmarks/research/s2_s3_track_b_audit.md`** | Research Audit | `READ-ONLY` | Qualitative assessment of native S2 CLI and S3 RepoHeart barriers | Track B Research |
| **`benchmarks/research/nov24_reconstruction_diff.json`** | Validation Data | `READ-ONLY` | Differential validation output reconstructing Nov 24 $T_0$ (`306/306` exact/reconstructed pass) | Collector Verification |
| **`benchmarks/research/nov24_reconstruction_diff.md`** | Validation Report | `READ-ONLY` | Summary report of Nov 24 differential gate and resolved schema/pagination bugs | Collector Verification |
| **`benchmarks/replay_dev/collection_manifest.json`** | Dataset Manifest | `LOCKED (READ-ONLY)` | SHA-256 & Tier A power manifest for `20` collected $T_{\text{dev}}$ snapshots (`310` clean Tier A) | Development Data |
| **`benchmarks/replay_eval/collection_manifest.json`** | Dataset Manifest | `LOCKED (READ-ONLY)` | SHA-256 & Tier A power manifest for `60` collected $T_{\text{eval}}$ snapshots (`759` clean Tier A, `1.17%` taint) | Evaluation Data |
| **`benchmarks/results/phase2_dev/tuned_configs.json`** | Config Lock | `READ-ONLY` | $T_{\text{dev}}$-tuned configurations for `S0`, `S2_adapted`, `S4_deterministic`, and `S4_llm_mercury3` (`v2_pr_turn_weighted`) | Calibration |
| **`benchmarks/results/phase2_dev/injection_audit_report.json`** | Gate Audit | `READ-ONLY` | Live Gate G4 adversarial prompt-injection test report (`PASS`, `6/6` checks, verified on `gemini-3.5-flash-lite`) | Safety Assurance |
| **`benchmarks/results/phase2_dev/t_dev_partial_summary.json`** | Evaluation Output | `READ-ONLY` | Partial $T_{\text{dev}}$ `gemini-3.6-flash` (`v1_balanced`, 14 runs) scorecard archived prior to Amendment 5 | Calibration |
| **`benchmarks/results/phase2_dev/raw_responses/*.json`** | Raw Archive | `READ-ONLY` | `57` git-tracked raw API payloads & fixtures (`injection_audit_fixture.json`, `mercury3_injection_fixture.json`, `15` `v1_balanced` / `2` `lite35` + `38` `mercury3` `T_dev` runs; archived verbatim via Git and SHA-256 hashed in `.agents/manifest.json`) | API Audit Trail |
| **`benchmarks/results/phase2_eval/final_eval_results.json`** | Evaluation Output | `READ-ONLY` | Complete `60`-unit held-out `T_eval` scorecards (all 8 systems incl. `S4_llm`), sensitivities & 2,000 CIs | Final Evaluation |
| **`benchmarks/results/phase2_eval/final_feasibility_report.md`** | Report | `READ-ONLY` | Final Phase 2 report: `CLEAR LOSS` vs `S2`/`LIFO`, retry & `flask`-separated audits, §8 disclosure & G2/G3 status | Deliverable Report |
| **`benchmarks/results/phase2_eval/raw_responses/*.json`** | Raw Archive | `READ-ONLY` | `118` git-tracked raw API payloads (`59` `lite35_*` + `59` `mercury3_*` non-empty `T_eval` units across 60 snapshots; `175` total raw archive JSONs across dev + eval, SHA-256 hashed in `.agents/manifest.json`) | API Audit Trail |
| **`src/replay/__init__.py`** | Source Code | `READ-WRITE` | Package exports for Phase 2 historical replay collector | Collector Package |
| **`src/replay/models.py`** | Source Code | `READ-WRITE` | Locked $T_{\text{dev}}/T_{\text{eval}}$ schedules, truncation budgets, and bot classifiers | Collector Package |
| **`src/replay/github_client.py`** | Source Code | `READ-WRITE` | Read-only HTTPS GitHub GraphQL/REST wrapper with mutation guard and retry backoff | Collector Package |
| **`src/replay/reconstructor.py`** | Source Code | `READ-WRITE` | Pure lifecycle/rename/edit/label/draft/SHA reconstructors, Tier A/B outcomes & digest | Collector Package |
| **`src/replay/collector.py`** | Source Code | `READ-WRITE` | Concurrent point-in-time GraphQL/REST orchestrator with SHA cache & pagination | Collector Package |
| **`src/replay/metrics.py`** | Source Code | `READ-WRITE` | `R_norm@10`, `NDCG@10`, two-level clustered bootstrap CIs & decision classifier | Evaluation Engine |
| **`src/maintainer_brief/__init__.py`** | Source Code | `READ-WRITE` | Package init for Phase 2 Maintainer Brief & historical baselines | S4 Package |
| **`src/maintainer_brief/security.py`** | Source Code | `READ-WRITE` | XML delimiter sanitization, compact JSONL wire encoding, and injection scanners | Safety Guard |
| **`src/maintainer_brief/verifier.py`** | Source Code | `READ-WRITE` | Mechanical grounding & cited-fact verifier checking items against clean digest | Grounding Guard |
| **`src/maintainer_brief/baselines.py`** | Source Code | `READ-WRITE` | Historical `FIFO`, `LIFO`, tunable `S0`, `S0_templated`, and tunable `S2_adapted` | Baseline Systems |
| **`src/maintainer_brief/features.py`** | Source Code | `READ-WRITE` | `S4_deterministic` pre-$T_0$ feature extractor & `T_dev` coordinate ascent tuner | Ablation System |
| **`src/maintainer_brief/llm_agent.py`** | Source Code | `READ-WRITE` | Pinned `gemini-3.5-flash-lite` primary `S4_llm` runner, `max_retries=15` 503 resilience & archive resume | Primary System |
| **`src/maintainer_brief/mercury_agent.py`** | Source Code | `READ-WRITE` | Secondary diagnostic `mercury-3` wrapper (`reasoning_effort="low"`, `max_tokens=49152`) & resume | Secondary Diagnostic |
| **`src/repokeeper/__init__.py`** | Source Code | `READ-WRITE` | Package init for decoupled RepoKeeper patrol module | Baseline Source |
| **`src/repokeeper/patrol.py`** | Source Code | `READ-WRITE` | Decoupled `scan_stale_issues`, `scan_ci_failures`, and mutation stub | Baseline Source |
| **`scripts/snapshot_collector.py`** | Tooling | `READ-WRITE` | Deterministic GitHub API collector and stratified sampler (Nov 24) | Data Engineering |
| **`scripts/historical_collector.py`** | Tooling | `READ-WRITE` | CLI runner for `--validate-nov24`, `--collect-dev`, and `--collect-eval` | Data Engineering |
| **`scripts/run_historical_eval.py`** | Tooling | `READ-WRITE` | Phase 2 `--tune-dev`, `--run-injection-audit`, `--run-eval`, `--with-mercury`, `--run-gemini-addon` runner | Evaluation Runner |
| **`scripts/s0_baseline.py`** | Tooling | `READ-WRITE` | Deterministic heuristic rule-based maintainer analyzer (S0) | Baseline Systems |
| **`scripts/s2_repokeeper_runner.py`** | Tooling | `READ-WRITE` | Sandboxed Track A mock runner (`MockGitHubClient`, `freezegun`, circuit breaker) | Baseline Systems |
| **`scripts/prepare_ground_truth.py`** | Tooling | `READ-WRITE` | Phase 1 synthetic regression generator & Cohen's Kappa calculator | Regression Tooling |
| **`scripts/score_evaluator.py`** | Tooling | `READ-WRITE` | Phase 1 regression retrieval & composite scoring engine | Regression Tooling |
| **`tests/test_historical_collector.py`** | Test Suite | `READ-WRITE` | Unit tests for point-in-time inversion, tainting, outcome tiers, and shared digest | CI Regression |
| **`tests/test_maintainer_brief.py`** | Test Suite | `READ-WRITE` | Unit tests for metrics, clustered bootstrap, verifier, injection fixtures & baselines | CI Regression |
| **`tests/test_s2_runner.py`** | Test Suite | `READ-WRITE` | Unit tests for S2 schema parity, circuit breaker, clock freeze, and SHA-256 | CI Regression |
| **`tests/test_score_evaluator.py`** | Test Suite | `READ-WRITE` | Unit tests for matching rules, zero-division guard, and S0 regression | CI Regression |
| **`.agents/README.md`** | Agent Registry | `READ-WRITE` | Overview of the `.agents` registry and tracking mechanisms | Agent Operations |
| **`.agents/FILES.md`** | Agent Registry | `READ-WRITE` | Human-readable index of every file in the repository | Agent Operations |
| **`.agents/manifest.json`** | Agent Registry | `READ-WRITE` | Machine-readable manifest with SHA-256 checksums and permissions | Agent Operations |
| **`.agents/ROLES.md`** | Agent Registry | `READ-WRITE` | Formal definitions of evaluation agents (S0–S4, Raters) | Agent Operations |
| **`.agents/SAFETY_RULES.md`** | Agent Registry | `READ-WRITE` | Operational boundaries, zero-mutation rule, prompt-injection defense | Agent Governance |
| **`.agents/skills/code-review-quality/SKILL.md`** | Agent Registry | `READ-ONLY` | Workspace-scoped Python/protocol/manifest quality audit skill (overrides global defaults) | Quality Assurance |

---

## 🔒 Checksum Verification Script

> [!NOTE]
> `.agents/manifest.json` omits itself from `"files"` (recorded via `"self_excluded": ".agents/manifest.json"`, avoiding a self-referential hash paradox) and hashes all `264` other git-tracked files (`89` core files + `175` raw API response JSONs: `57` in `benchmarks/results/phase2_dev/raw_responses/*.json` + `118` in `benchmarks/results/phase2_eval/raw_responses/*.json`). Every entry in `manifest['files']` verifies with `0` mismatches.

To audit file integrity across all manifest-tracked files:
```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -c "
import json, hashlib

with open('.agents/manifest.json') as f:
    manifest = json.load(f)

assert '.agents/manifest.json' not in manifest['files'], 'manifest must omit self-entry'
mismatches = 0
for fpath, meta in manifest['files'].items():
    try:
        with open(fpath, 'rb') as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        match = (digest == meta.get('sha256'))
        if not match:
            mismatches += 1
        status = 'OK' if match else 'HASH MISMATCH'
        print(f'{fpath:55} : {status}')
    except FileNotFoundError:
        mismatches += 1
        print(f'{fpath:55} : MISSING')
print(f'Verified {len(manifest[\"files\"])} entries, mismatches={mismatches}')
"
```
