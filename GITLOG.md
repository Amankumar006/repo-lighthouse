# Git Log & Version History

This document tracks all version-controlled milestones, commit history, and branching conventions for the **Repo-Lighthouse** project.

---

## 📌 Commit History Log

### Commit `3814144` (Post-Merge Docs, `GITLOG`, Registry & 264-File Manifest Sync)
* **Commit:** `3814144`
* **Date:** 2026-11-28 21:09:34 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(governance)`
* **Subject:** sync docs, GITLOG, FILES/README, and 264-file manifest.json
* **Files Added/Modified:**
  - `.agents/FILES.md`, `.agents/README.md`, `.agents/manifest.json`, `CHANGELOG.md`, `EXPERIMENT_TRACKER.md`, `GITLOG.md`.

### Commit `c0a09ed` (Governance Docs, Tracking Registries & `.gitignore` Sync)
* **Commit:** `c0a09ed`
* **Date:** 2026-11-28 20:59:56 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(governance)`
* **Subject:** sync docs, tracking registries, and .gitignore through c5e4d84
* **Files Added/Modified:**
  - `.agents/FILES.md`, `.agents/README.md`, `.agents/ROLES.md`, `.gitignore`, `CHANGELOG.md`, `EXPERIMENT_TRACKER.md`, `GITLOG.md`, `README.md`.

### Commit `56d0554` (CLI Safety, Fail-Closed Checksums & `--dry-run-verify` Patrol)
* **Commit:** `56d0554`
* **Date:** 2026-11-28 20:59:30 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `fix(cli)`
* **Subject:** harden snapshot checksums, --dry-run-verify patrol, score_evaluator composite flag, and prepare_ground_truth CLI
* **Files Added/Modified:**
  - `scripts/prepare_ground_truth.py`, `scripts/s2_repokeeper_runner.py`, `scripts/score_evaluator.py`, `tests/test_s2_runner.py`, `tests/test_score_evaluator.py`.

### Commit `ba9d6f5` (Maintainer Brief Sanitizer, Verifier Strict Types & `PerDay` Error Archival)
* **Commit:** `ba9d6f5`
* **Date:** 2026-11-28 21:01:15 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `fix(brief)`
* **Subject:** harden security sanitizer, verifier type checks, and PerDay error archival
* **Files Added/Modified:**
  - `src/maintainer_brief/llm_agent.py`, `src/maintainer_brief/security.py`, `src/maintainer_brief/verifier.py`, `tests/test_maintainer_brief.py`.

### Commit `ee57b9a` (GraphQL/REST Firewall & PR Review Edit/Dismissal Anti-Leakage)
* **Commit:** `ee57b9a`
* **Date:** 2026-11-28 21:04:09 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `fix(replay)`
* **Subject:** harden GraphQL/REST firewall and close PR review edit/dismissal leakage
* **Files Added/Modified:**
  - `src/replay/collector.py`, `src/replay/github_client.py`, `src/replay/reconstructor.py`, `tests/test_historical_collector.py`.

### Commit `c5e4d84` (Scope Hygiene, GITLOG Sync & Agent 2 Clean-Room Audit)
* **Commit:** `c5e4d84`
* **Date:** 2026-11-26 19:21:29 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(hygiene)`
* **Subject:** sanitize scope docx, sync GITLOG through 3f4b73a, and add Agent 2 clean-room audit
* **Files Added/Modified:**
  - `docs/Open-Source Agent Series Scope Research and Where to Start.docx`, `docs/research/agent2_landscape_audit.md`, `docs/designs/SITEMAP.md`, `README.md`, `CHANGELOG.md`, `GITLOG.md`, `.agents/FILES.md`, `.agents/manifest.json`.

### Commit `3f4b73a` (Workspace Isolation Rule & Scoped Quality Skill)
* **Commit:** `3f4b73a`
* **Date:** 2026-11-26 19:09:30 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(config)`
* **Subject:** add GEMINI.md isolation rule and workspace-scoped code-review-quality skill
* **Files Added/Modified:**
  - `GEMINI.md`, `.agents/skills/code-review-quality/SKILL.md`, `.agents/FILES.md`, `.agents/manifest.json`.

### Commit `d4a3e34` (Retry Deviation Wording Correction)
* **Commit:** `d4a3e34`
* **Date:** 2026-11-26 18:11:50 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(phase2)`
* **Subject:** report fzf@2026-08-16 4-JSON-retry deviation accurately
* **Files Added/Modified:**
  - `benchmarks/results/phase2_eval/final_feasibility_report.md`, `CHANGELOG.md`, `.agents/manifest.json`.

### Commit `2cc8d85` (Secret Pattern Ignore Hardening)
* **Commit:** `2cc8d85`
* **Date:** 2026-11-26 16:44:52 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(security)`
* **Subject:** ignore .env, .env.*, *.key, and *.pem in .gitignore
* **Files Added/Modified:**
  - `.gitignore`, `.agents/manifest.json`.

### Commit `afd5fa5` (Open-Source MIT License & Portable Markdown Links)
* **Commit:** `afd5fa5`
* **Date:** 2026-11-26 13:14:13 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(oss)`
* **Subject:** add MIT LICENSE and make root markdown links portable for GitHub
* **Files Added/Modified:**
  - `LICENSE`, `.gitignore`, `README.md`, `CHANGELOG.md`, `EXPERIMENT_TRACKER.md`, `.agents/README.md`, `.agents/FILES.md`, `.agents/manifest.json`.

### Commit `9cbcecc` (Pre-Freeze CLEAR LOSS Report Finalization & Audits)
* **Commit:** `9cbcecc` (Tagged `phase2-final`)
* **Date:** 2026-11-26 13:01:08 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(phase2)`
* **Subject:** finalize CLEAR LOSS report wording, retry audit, and Flask-separated tables
* **Files Added/Modified:**
  - `benchmarks/results/phase2_eval/final_feasibility_report.md`, `README.md`, `CHANGELOG.md`, `GITLOG.md`, `.agents/FILES.md`, `.agents/manifest.json`.

### Commit `e5d693b` (Complete 60/60 Primary `S4_llm` Held-Out `T_eval` Execution & `CLEAR LOSS` Lock)
* **Commit:** `e5d693b` (Tagged `phase2-eval-raw`)
* **Date:** 2026-11-26 11:22:30 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(phase2)`
* **Subject:** complete primary S4_llm T_eval run and lock CLEAR LOSS (NO-GO / PIVOT) verdict
* **Files Added/Modified:**
  - `benchmarks/results/phase2_eval/raw_responses/lite35_*.json` (`60` units, `59` non-empty API runs, `1.3M` total), `final_eval_results.json`, `final_feasibility_report.md`, tracking docs, and `.agents/manifest.json` (`86` verified files).

### Commit `e31d4be` (Amendment 7 Prompt Lock & Gate Framing Corrections)
* **Commit:** `e31d4be`
* **Date:** 2026-11-26 09:40:28 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** ratify Amendment 7 prompt lock and fix report/gate framing before Gemini T_eval pass

### Commit `900083e` (60-Unit Held-Out `T_eval` Baselines + Non-Gating Mercury-3 & Report)
* **Commit:** `900083e`
* **Date:** 2026-11-25 21:13:20 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(phase2)`
* **Subject:** complete 60-unit held-out T_eval, grounding audit, and final feasibility report
* **Files Added/Modified:**
  - `benchmarks/results/phase2_eval/{final_eval_results.json,final_feasibility_report.md}` and `benchmarks/results/phase2_eval/raw_responses/mercury3_*` (`60` units, `59` non-empty API runs).
  - Updated `EXPERIMENT_TRACKER.md`, `CHANGELOG.md`, `GITLOG.md`, `README.md`, and `.agents/` (`86` tracked files).

### Commit `1b95f4c` (Pre-`T_eval` Freeze of Unified Amendment 6 `T_dev` Configurations)
* **Commit:** `1b95f4c`
* **Date:** 2026-11-25 20:49:23 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(phase2)`
* **Subject:** freeze Amendment 6 low-effort T_dev tuned_configs pre-T_eval
* **Files Added/Modified:**
  - `benchmarks/results/phase2_dev/tuned_configs.json` (`mercury-3` `low` effort across all `20` `T_dev` units: `v1_balanced = 0.5962`, `v2_pr_turn_weighted = 0.6282`, `NDCG@10 = 0.6338`), `benchmarks/results/phase2_dev/raw_responses/mercury3_*`, and `.agents/manifest.json`.

### Commit `fdeb775` (TPM Reservation & Retry-Delay Fix Across HTTP 503s)
* **Commit:** `fdeb775`
* **Date:** 2026-11-25 20:38:01 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `fix(phase2)`
* **Subject:** preserve TPM accounting across 503 retries and order mercury dev tuning first

### Commit `a8dc30e` (Protocol Amendment 6 Ratification)
* **Commit:** `a8dc30e`
* **Date:** 2026-11-25 20:19:40 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(phase2)`
* **Subject:** ratify Amendment 6 (503 retry/resume resilience + mercury-3 low effort)

### Commit `cc166b6` (Amendment 5 Pre-Eval Freeze & 60 Held-Out `T_eval` Snapshots)
* **Commit:** `cc166b6`
* **Date:** 2026-11-25 19:33:40 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `chore(phase2)`
* **Subject:** freeze Amendment 5 S4 code, T_dev configs, and 60 T_eval snapshots
* **Files Added/Modified:**
  - `docs/protocol_locked.md` (Amendment 5), `src/maintainer_brief/{llm_agent,mercury_agent}.py`, `scripts/run_historical_eval.py`, `tests/test_maintainer_brief.py`.
  - `benchmarks/replay_eval/collection_manifest.json` (`10` repos × `6` cutoffs, `759` clean Tier A outcomes, `1.17%` taint share), `benchmarks/results/phase2_dev/tuned_configs.json` (`mercury-3` `medium` dev tuning).
  - Updated tracking docs and `.agents/manifest.json` (`84` files).

### Commit `8d5c807` (Amendment 4, `T_dev` Tuning, Gate G4 Audit Pass & Quota Pause)
* **Commit:** `8d5c807`
* **Date:** 2026-11-25 11:24:00 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(phase2)`
* **Subject:** ratify Amendment 4 (gemini-3.6-flash), tune baselines on T_dev, pass G4 audit, archive partial dev LLM runs pre-quota
* **Files Added/Modified:**
  - `docs/protocol_locked.md` (Amendment 4), `src/maintainer_brief/*`, `scripts/run_historical_eval.py`, `tests/test_maintainer_brief.py`.
  - `src/replay/{collector,github_client,metrics,reconstructor}.py` + `tests/test_historical_collector.py` (`306/306` Nov 24 diff verified with push/CI taint fixes).
  - `benchmarks/replay_dev/collection_manifest.json`, `benchmarks/results/phase2_dev/{tuned_configs,injection_audit_report,t_dev_partial_summary}.json`, and `benchmarks/results/phase2_dev/raw_responses/*`.

### Commit `b0b8890` (Point-in-Time Historical Reconstructor & Nov 24 Diff Gate Pass)
* **Commit:** `b0b8890`
* **Date:** 2026-11-25 10:13:20 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `feat(collector)`
* **Subject:** implement point-in-time historical reconstructor and pass Nov 24 diff gate (306/306)
* **Files Added/Modified:**
  - `src/replay/*`, `scripts/historical_collector.py`, `tests/test_historical_collector.py`.
  - `benchmarks/research/nov24_reconstruction_diff.{json,md}` (`Delgan/loguru` `255/255`, `fastapi/typer` `47/47`, `pallets/flask` `4/4`).
  - Updated tracking docs and `.agents/manifest.json`.

### Commit `913b096` (Permanent Pre-Collector Protocol Freeze & Normalized Recall@10 Lock)
* **Commit:** `913b096`
* **Date:** 2026-11-25 10:00:35 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** freeze protocol text pre-collector, lock R_norm@10, recompute real Tier A dev power, and set shared budget/cost caps
* **Files Added/Modified:**
  - `docs/protocol_locked.md`: Permanently froze §§1–9 + Amendments 1–3 prior to collector code; locked `R_norm, Tier A@10`, shared `120k`-token digest, `$15`/`$10` cost ceilings, identical-prompt retry rules, and Nov 24 differential gate.
  - `benchmarks/corpus_intake.json`: Updated with recomputed strict Tier A dev counts (`245` clean Tier A, `0` tainted, `149` norm slots) and selection-bias / tie-break disclosures.
  - `docs/designs/historical_replay_benchmark.md`, `docs/research/outcome_based_evaluation.md`, `EXPERIMENT_TRACKER.md`, `CHANGELOG.md`, `GITLOG.md`, `README.md`, `.agents/manifest.json`.

### Commit `b0509ad` (Amendment 3 Five Statistical Fixes & 10-Repo Intake Lock)
* **Commit:** `b0509ad`
* **Date:** 2026-11-25 04:41:25 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** close 5 Amendment 3 statistical gaps and lock 10-repo corpus from T_dev intake check
* **Files Added/Modified:**
  - `benchmarks/corpus_intake.json`: Screened 49 OSS candidates strictly on `T_dev` and locked $M = 10$ qualifying repositories.
  - `docs/protocol_locked.md`, `docs/designs/historical_replay_benchmark.md`, `docs/research/outcome_based_evaluation.md`: Added $\text{CI}_{95\%,\text{lower}} > 0$ requirement, $M \ge 8$ repo rule, equal `T_dev` baseline tuning budget, and `thinking_level = "MEDIUM"` / raw response pinning.
  - `EXPERIMENT_TRACKER.md`, `CHANGELOG.md`, `GITLOG.md`, `README.md`, `.agents/FILES.md`, `.agents/ROLES.md`, `.agents/manifest.json`.

### Commit `50a3aa7` (Protocol Amendment 3 Ratification)
* **Commit:** `50a3aa7`
* **Date:** 2026-11-25 04:13:41 +0530
* **Author:** Amankumar006 <006amanraj@gmail.com>
* **Type:** `docs(protocol)`
* **Subject:** ratify Amendment 3 with primary rule, post-cutoff windows, clustered CIs, sequence disclosure, and 72h time-box
* **Files Added/Modified:**
  - `docs/protocol_locked.md`: Ratified Amendment 3 prior to historical collector or `S4` code.
  - `docs/designs/historical_replay_benchmark.md`, `docs/research/outcome_based_evaluation.md`, `docs/designs/day_4_maintainer_brief_architecture.md`, `docs/designs/SITEMAP.md`.
  - `README.md`, `CHANGELOG.md`, `GITLOG.md`, `EXPERIMENT_TRACKER.md`, `.agents/FILES.md`, `.agents/ROLES.md`, `.agents/manifest.json`.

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
