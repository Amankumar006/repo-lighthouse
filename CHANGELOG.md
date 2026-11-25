# Changelog

All notable changes to the **Repo-Lighthouse** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned (Time-Boxed Through 2026-11-28)
- **Phase 2 Collector Build:** Implement timeline/edit/force-push historical reconstructor for the locked 10-repository corpus ([benchmarks/corpus_intake.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/corpus_intake.json)).
- **Equal `T_dev` Tuning & Freeze:** Tune `S0`, `S2_adapted`, `S4_deterministic`, and `S4_llm` identically on `T_dev_1..2` (`Jan 15 – Mar 17, 2026`), freezing all configs & `S4` code SHA prior to `T_eval`.
- **Single-Window `T_eval` Execution:** Run `S4_llm` (`gemini-3.8-flash`, `temperature=0.0`, `thinking_level="MEDIUM"`, Search Grounding OFF) across `T_eval_1..6` inside one $\le 24\text{h}$ UTC pass, archiving raw provider payloads.
- **Clustered Inference & Decision:** Compute hierarchical 95% repo-and-cutoff bootstrap CIs and resolve `GO` / `INCONCLUSIVE` / `PIVOT`.
- **$T_0 + 14$ Check (Dec 8, 2026):** Run descriptive prospective outcome audit on frozen Nov 24 snapshots.

---

## [0.5.2] - 2026-11-25 (Final Pre-Collector Protocol Freeze & 5 Statistical Refinements)

### Added & Changed
- **Recomputed Real Tier A Power & Taint Audit (`T_dev_1..2`):** Re-evaluated all 10 locked repositories under strict Amendment 3 Tier A rules and taint checks (`benchmarks/corpus_intake.json`), confirming **`245` clean Tier A items (`122.5`/30d), `0` tainted, `12` Tier B only, and `149` normalized recall slots (`74.5`/30d)**.
- **Normalized Recall@10 Primary Measure (`R_norm, Tier A@10`):** Locked $\frac{\sum |S_{r,k} \cap A_{r,k}|}{\sum \min(10, |A_{r,k}|)}$ as the primary evaluation measure (with Raw Tier A Outcome Recall@10 reported alongside).
- **Selection Bias & Tie-Break Record:** Documented exact 4-step deterministic tie-break rules across the 14 qualifying candidates and disclosed selection bias toward active, moderately sized projects.
- **Shared Input Budget, Cost Ceiling & Retry Rules:** Locked universal per-item truncation digest (`<=500` open items, `200`-char title, `600`-char body, `3` recent comments `<=300` chars, `120k` token cap), `$15.00 USD` Phase 2 cost ceiling (`$10.00` eval pass), and identical-prompt-only transient retries.
- **Permanent Protocol Freeze & Nov 24 Differential Check:** Permanently froze `docs/protocol_locked.md` (§§1–9, Amendments 1–3) prior to starting collector implementation (`Amendment 4+` required thereafter).

---

## [0.5.1] - 2026-11-25 (Amendment 3 Statistical Fixes & Pre-Collector Corpus Lock)

### Added & Changed
- **Pre-Collector Corpus Intake Check & Lock ([benchmarks/corpus_intake.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/corpus_intake.json)):**
  - Screened 49 public OSS candidates strictly on `T_dev` (`Jan 15 – Mar 17, 2026`) without peeking at `T_eval`.
  - Locked **$M = 10$ repositories** ($M \ge 8$ required for repo-level bootstrap) across 4 ecosystems (`Delgan/loguru`, `fastapi/typer`, `pallets/flask`, `Textualize/rich`, `honojs/hono`, `remotion-dev/remotion`, `eslint/eslint`, `caddyserver/caddy`, `junegunn/fzf`, `ratatui/ratatui`), recording `229` pre-existing maintainer-acted items across `T_dev_1 + T_dev_2` ($\approx 114.5$/30d) and `0` deleted edits.
- **Five Methodological Gaps Closed in [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) & [docs/designs/historical_replay_benchmark.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/historical_replay_benchmark.md):**
  1. Added **$\text{CI}_{95\%,\text{lower}}(\Delta R) > 0.00$** requirement to `CLEAR WIN (GO)`; point estimates $\ge +0.05$ whose clustered CI straddles $0$ classify as `INCONCLUSIVE`.
  2. Required **$M \ge 8$ repositories** for valid repo-level clustered bootstrap CIs (otherwise forcing descriptive reporting up front).
  3. Locked the 10-repository roster prior to collector code or `S4` execution.
  4. Granted **`S0`** and **`S2_adapted`** the exact same `T_dev` tuning budget as `S4`, frozen at the same commit SHA before `T_eval`.
  5. Expanded `S4_llm` pinning beyond temperature: `thinking_level = "MEDIUM"`, `max_output_tokens = 8192`, `search_grounding = False`, complete raw API response archival, single $\le 24\text{h}$ UTC eval pass, and frozen code SHA.
- **Synchronized Tracking & Governance:** Updated `EXPERIMENT_TRACKER.md`, `GITLOG.md`, `README.md`, and `.agents/`.

---

## [0.5.0] - 2026-11-25 (Protocol Amendment 3 & Historical Outcome Evaluation Design)

### Added & Changed
- **Ratified Protocol Amendment 3 (`50a3aa7`, [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)):** Established single primary metric (`R_substantive@10` + `NDCG@10`), post-March-2026 `T_eval_1..6` cutoffs, clustered bootstrap CIs, chronological sequence disclosure, 72-hour time-box (deadline Nov 28, 2026), and construct-validity constraints.
- **Empirical Outcome Research & Architecture:** Finalized [docs/research/outcome_based_evaluation.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md) and [docs/designs/historical_replay_benchmark.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/historical_replay_benchmark.md).

---

## [0.4.0] - 2026-11-24 (Amendment 2 & Day 4 Architecture Design)

### Added
- **Protocol Amendment 2 (`64985f0`):** Disclosed programmatic generation of Day 2 synthetic ground truth (`rate_item_rater1`, `rate_item_rater2`), paused Day 4 S4 implementation, and generated blind human labeling packet.
- **Day 4 S4 Architecture (`462aa83`):** Created [docs/designs/day_4_maintainer_brief_architecture.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/day_4_maintainer_brief_architecture.md).

---

## [0.3.0] - 2026-11-24 (Day 3 Feasibility Study Deliverables)

### Added
- **Adapted RepoKeeper Package & Sandboxed Runner ($S2_{\text{adapted}}$, `ae4d0e2`):** Implemented `src/repokeeper/patrol.py`, `scripts/s2_repokeeper_runner.py`, `scripts/score_evaluator.py`, and 8 passing regression tests.
- **Protocol Amendment 1 & Review Swarm (`2e023d0`, `366115e`):** Ratified $\text{Recall@10}_{\text{norm}}$, Landis & Koch calibration, and multi-persona Goldfish architecture reviews.

---

## [0.2.0] - 2026-11-24 (Day 2 Feasibility Study Deliverables)

### Added
- Pilot ground truth scripts, S0 heuristic execution (`benchmarks/results/s0/`), and `gh-aw` trial audit (`8e2b7ae`).

---

## [0.1.0] - 2026-11-24 (Day 1 Feasibility Study Setup)

### Added
- Initialized repository, locked initial protocol, and captured SHA-256 frozen $T_0$ snapshots (`8481f2c`).
