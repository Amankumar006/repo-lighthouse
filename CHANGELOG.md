# Changelog

All notable changes to the **Repo-Lighthouse** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned (Time-Boxed Through 2026-11-28)
- **Phase 2 Collector & Corpus Freeze:** Implement timeline/edit/force-push historical reconstructor and freeze 3–4 additional repos screened solely on `T_dev` (`Jan–Mar 2026`).
- **Phase 2 Execution:** Run `FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`, and `S4_llm` (`gemini-3.8-flash`) on locked post-cutoff `T_eval_1..6` windows (`May–Nov 2026`).
- **Phase 2 Evaluation:** Compute hierarchical repo-and-cutoff clustered 95% bootstrap CIs and apply the Amendment 3 decision / stopping rules.
- **$T_0 + 14$ Check (Dec 8, 2026):** Run descriptive prospective outcome audit on frozen Nov 24 snapshots.

---

## [0.5.0] - 2026-11-25 (Protocol Amendment 3 & Historical Outcome Evaluation Design)

### Added & Changed
- **Ratified Protocol Amendment 3 ([docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)):**
  - **Explicit Primary Decision Rule:** Replaced four-condition non-compensatory rule with a single primary endpoint (**Pooled Tier A Substantive Outcome Recall@10** paired with **Weighted NDCG@10**), compared against $\max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$ with a $+5.0$ percentage-point win margin (`Delta NDCG >= 0.00`) and explicit `INCONCLUSIVE` deadband/underpowered procedures; kept `S4_deterministic`, `S0_templated`, and `FIFO` as secondary ablations.
  - **Anti-Memorization Guard:** Verified deprecation of `gemini-2.5-flash` (auto-routing Dec 1, 2026) and pinned `gemini-3.8-flash` (`temperature=0.0`, Google Search Grounding disabled; published knowledge cutoff **March 2026**). Locked `T_eval_1..6` strictly post-cutoff (`2026-05-15` to `2026-11-16`) and confined tuning to pre-cutoff `T_dev_1..2` (`2026-01-15` to `2026-03-17`).
  - **Clustered Statistical Inference:** Required 95% two-level hierarchical clustered bootstrap CIs (resampled by repository then cutoff) plus `(repo, cutoff)` block sensitivity; prohibited item-level i.i.d. CIs.
  - **Chronological Sequence Disclosure:** Formally documented that Amendment 3 was authored after observing `S0`/`S2_adapted` outputs, discovering synthetic AI-label circularity, and measuring Nov 2026 activity base rates, and committed strictly prior to any historical collector or S4 implementation code.
  - **Engineering Time-Box & Stopping Rule:** Enforced a 72-hour engineering time-box (deadline **November 28, 2026**); triggers descriptive-only publication and pivot to Agent 2 if clean Tier A outcomes $< 50$ or taint share $> 20\%$.
  - **Construct Validity Mandate:** Codified that outcome replay measures near-term action prediction rather than normative attention value or maintainer usefulness.
- **Empirical Outcome Research & Architecture:**
  - Updated [docs/research/outcome_based_evaluation.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md) with empirical GitHub API reconstruction limits, 8 maintainer action signals, 4-class actor taxonomy, and Nov 10–24 base-rate proof (`10` pre-existing items acted across all 3 repos).
  - Updated [docs/designs/historical_replay_benchmark.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/historical_replay_benchmark.md) and [docs/designs/SITEMAP.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/SITEMAP.md).
- **Synchronized Tracking & Governance:** Updated [README.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/README.md), [EXPERIMENT_TRACKER.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md), [GITLOG.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/GITLOG.md), and [`.agents/`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents).

---

## [0.4.0] - 2026-11-24 (Amendment 2 & Day 4 Architecture Design)

### Added
- **Protocol Amendment 2 (`64985f0`):** Disclosed programmatic generation of Day 2 synthetic ground truth (`rate_item_rater1`, `rate_item_rater2`), reclassified Day 2–3 quantitative results as Phase 1 pilot, paused Day 4 S4 implementation, and generated blind human labeling packet ([human_labeling_worksheet.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/human_labeling_worksheet.md) and `.csv`).
- **Day 4 S4 Architecture (`462aa83`):** Created [docs/designs/day_4_maintainer_brief_architecture.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_4_maintainer_brief_architecture.md) defining prompt-injection sanitization, mechanical grounding verifier, and ablation controls.

---

## [0.3.0] - 2026-11-24 (Day 3 Feasibility Study Deliverables)

### Added
- **Adapted RepoKeeper Package & Sandboxed Runner ($S2_{\text{adapted}}$, `ae4d0e2`):** Implemented `src/repokeeper/patrol.py`, `scripts/s2_repokeeper_runner.py` (with `MockGitHubClient`, `freezegun` $T_0$ clock freeze, and `ReadOnlyViolationError` circuit breaker), and `scripts/score_evaluator.py`.
- **Protocol Amendment 1 & Review Swarm (`2e023d0`, `366115e`):** Ratified $\text{Recall@10}_{\text{norm}}$, Landis & Koch calibration, Flask low-backlog control reclassification, and multi-persona Goldfish architecture review reports in `docs/designs/`.
- **Automated Test Suite:** Added `tests/test_s2_runner.py` and `tests/test_score_evaluator.py` (8/8 tests passing).

---

## [0.2.0] - 2026-11-24 (Day 2 Feasibility Study Deliverables)

### Added
- **Pilot Labeling & Cohen's $\kappa$ (`8e2b7ae`):** Created `scripts/prepare_ground_truth.py`, `rater_1_labels.json`, `rater_2_labels.json`, `golden_ground_truth.json`, and `ground_truth_report.md`.
- **S0 Heuristic Execution:** Updated `scripts/s0_baseline.py` and generated reports in `benchmarks/results/s0/`.
- **GitHub Agentic Workflows (`gh-aw`) Audit:** Proved `--logical-repo` routes to live upstream GitHub APIs in `benchmarks/research/gh_aw_audit.md`.

---

## [0.1.0] - 2026-11-24 (Day 1 Feasibility Study Setup)

### Added
- Initialized repository, locked initial protocol ([docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)), and captured SHA-256 frozen $T_0$ snapshots (`8481f2c`).
