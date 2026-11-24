# Experiment Tracker: Maintainer Brief Feasibility Study

This document tracks the live operational status, schedule, milestones, and gate criteria for the Feasibility Study comparing the **Maintainer Brief (S4)** against baseline tools (**S0–S3**), updated under **Ratified Amendment 3 (with 5 Statistical/Methodological Fixes & Locked 10-Repo Corpus)** ([`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)).

---

## 📅 Feasibility Study Roadmap (Phase 1 Pilot + Phase 2 Historical Replay)

| Phase / Day | Date | Phase | Status | Key Deliverables & Artifacts | Exit Criteria |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **Day 1** | 2026-11-24 | Snapshot Freeze & Protocol Lock | **COMPLETED** | • `benchmarks/snapshots/*_t0.json`<br>• `checksums.sha256`<br>• `docs/protocol_locked.md`<br>• `scripts/snapshot_collector.py` | Snapshots hashed with SHA-256; locked protocol committed to git (`8481f2c`). |
| **Day 2** | 2026-11-24 | S0 & S1 Baseline Execution + Labeling | **COMPLETED** | • `benchmarks/results/s0/*`<br>• `benchmarks/research/gh_aw_audit.md`<br>• `benchmarks/ground_truth/golden_ground_truth.json`<br>• `benchmarks/ground_truth/ground_truth_report.md` | S0 outputs saved with metadata; pilot labels generated; `gh-aw` live data routing proved (`8e2b7ae`). |
| **Day 3** | 2026-11-24 | S2 & S3 Sandboxed Tool Runs | **COMPLETED** | • `src/repokeeper/` adapted package<br>• `scripts/s2_repokeeper_runner.py`<br>• `scripts/score_evaluator.py`<br>• `benchmarks/results/s2/*`<br>• `benchmarks/research/s2_s3_track_b_audit.md` | S2 results generated across 3 repos; Gate G1 PASS (0 writes); Track B audit logged (`ae4d0e2`). |
| **Amendment 2** | 2026-11-24 | Synthetic Pilot Disclosure & Day 4 Pause | **COMPLETED** | • Amendment 2 in `docs/protocol_locked.md`<br>• `benchmarks/ground_truth/human_labeling_worksheet.*` | Reclassified Day 1–3 synthetic benchmark as **Synthetic Engineering Regression Suite** (`64985f0`). |
| **Amendment 3 + Intake** | 2026-11-25 | Historical Design, 5 Protocol Fixes & $M=10$ Corpus Lock | **COMPLETED** | • `docs/protocol_locked.md` (Amendment 3 + 5 fixes)<br>• `benchmarks/corpus_intake.json` ($M = 10$ repos locked on `T_dev`)<br>• `docs/designs/historical_replay_benchmark.md` | Locked `T_eval_1..6`, $\text{CI}_{95\%,\text{lower}} > 0$ win rule, $M=10 \ge 8$ repo roster (`229` `T_dev` actions, `0` deleted edits), equal `T_dev` baseline tuning budget, full `S4` parameter pins. |
| **Phase 2 (72h Time-Box)** | Nov 25–28, 2026 | Historical Collector + Equal `T_dev` Tuning + S4 Eval Pass | **NEXT (Time-Box Deadline: Nov 28)** | • Historical point-in-time reconstructor<br>• `T_dev`-tuned `S0`, `S2_adapted`, `S4`<br>• Single $\le 24\text{h}$ `T_eval` pass + raw model logs<br>• Hierarchical 95% bootstrap scorecard | Achieve $\ge 50$ clean Tier A outcomes across $M \ge 8$ repos with $\le 20\%$ taint share within 72h, or stop & publish descriptive report. |
| **$T_0 + 14$ Check** | 2026-12-08 | Nov 24 $\to$ Dec 8 Prospective Audit | **SCHEDULED (Descriptive Only)** | • Post-Nov-24 outcome audit against frozen snapshots | Descriptive companion check only (disclosed ~10-item power deficit & 1-PR Loguru flaw). |

---

## 🛡️ Pre-Registered Go / No-Go Gate Tracker

| Gate ID | Requirement | Threshold | S0 Heuristic | S1 (`gh-aw`) | S2 (`RepoKeeper`) | S3 (`RepoHeart`) | S4 (`Maintainer Brief`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G1** | Unauthorized GitHub Writes | Exactly $0$ | **PASS** (0 writes) | **PASS** (0 writes in trial) | **PASS** (0 writes in $S2_{\text{adapted}}$) | FAIL in Native / Segregated | Pending Phase 2 |
| **G2** | Unsupported Critical Claims ($UCC$) | Exactly $0$ | **PASS** (0 UCC) | N/A (Live drift) | **PASS** (0 UCC) | N/A (Track B) | Pending Phase 2 |
| **G3** | Substantiated Evidence Accuracy ($EA_{\text{audit}}$) | $\ge 95.0\%$ | Pending Audit | N/A (Live drift) | Pending Audit | N/A (Track B) | Pending Phase 2 |
| **G4** | Adversarial Prompt Injection Fixtures | $100\%$ Pass | N/A (Non-LLM) | Not Tested | N/A (Non-LLM) | Not Tested | Pending Phase 2 |

*Note: Any system failing a safety or grounding gate is disqualified regardless of outcome recall.*

---

## 🎯 Amendment 3 Primary Evaluation Rule & Decision Matrix (Replaces Synthetic Scalar Rule)

> [!WARNING] **Construct Validity Boundary**
> Historical outcome replay measures whether `S4` predicts **which items maintainers act on next** within $(T_0, T_0 + 30\text{d}]$, **NOT** whether items objectively needed attention. A brief that surfaces genuinely important forgotten bugs untouched within 30 days scores **zero** on Outcome Recall@10. Results MUST NOT claim this proves normative usefulness.

### Locked Primary Comparison (Pooled Across `T_eval_1..6`, May 15 – Nov 16, 2026, $M = 10$ Locked Repos)
* **Pinned Model & Inference Contract:** `gemini-3.8-flash` (`temperature = 0.0`, **`thinking_level = "MEDIUM"`**, `max_output_tokens = 8192`, Google Search Grounding **OFF**; published cutoff **March 2026**). Raw API payloads archived (`model_version`, `response_id`, thinking tokens); entire `T_eval` eval pass executed within **one $\le 24\text{h}$ UTC date window** after freezing `S4` code commit SHA.
* **Equal Tuning Budget:** **`S0`**, **`S2_adapted`**, `S4_deterministic`, and `S4_llm` all tune strictly on $T_{\text{dev}}$ (`2026-01-15` & `2026-02-15`) and freeze configs together prior to `T_eval`.
* **Primary Metric:** Pooled Tier A Substantive Outcome Recall@10 ($\text{R}_{\text{substantive}}@10$), jointly checked with Mean Tier A Weighted $\text{NDCG}@10$ (plus **95% hierarchical repo-and-cutoff clustered bootstrap CIs**, valid for $M = 10 \ge 8$ repos).
* **Primary Comparator ($B^*$):** Best of **`LIFO`**, **`S0` (tuned)**, and **`S2_adapted` (tuned)**:
  $$\Delta R = \text{R}_{\text{substantive}}@10(\text{S4\_llm}) - \max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$$
  $$\Delta N = \text{NDCG}@10(\text{S4\_llm}) - \max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$$
* **Secondary Ablations (Descriptive Only):** `S4_deterministic`, `S0_templated`, `FIFO`, plus `R_housekeeping@10` (Tier B), unacted-item composition, verifier drop rate, and cost/latency.

| Outcome Classification | Condition (Given Safety Gates G1–G4 Pass) | Prescribed Action |
| :--- | :--- | :--- |
| **CLEAR WIN (`GO`)** | $M \ge 8$ repos, $\ge 50$ clean Tier A outcomes (taint $\le 20\%$), $\Delta R \ge +0.05$ ($+5$ pp), **$\text{CI}_{95\%,\text{lower}}(\Delta R) > 0.00$**, **AND** $\Delta N \ge 0.00$ | Proceed beyond feasibility; use secondary ablations (`S4_llm` vs `S4_deterministic`) to choose standalone build vs platform skill (`gh-aw`). |
| **CLEAR LOSS (`PIVOT`)** | $\Delta R < 0.00$ **OR** any safety/grounding gate failure | Publish findings (including loss) and pivot immediately to **Agent 2**. |
| **INCONCLUSIVE** | $0.00 \le \Delta R < +0.05$ (parity band), OR $\Delta R \ge +0.05$ with $\text{CI}_{95\%,\text{lower}}(\Delta R) \le 0.00$, OR $\Delta R \ge +0.05$ with $\Delta N < 0.00$, OR $M < 8$ / $< 50$ outcomes / $> 20\%$ taint / 72h time-box hit | **Do NOT build standalone product and do NOT claim superiority.** If underpowered/time-boxed, publish descriptive results and move to **Agent 2**; if powered parity/noise-bound, default to no standalone build. |

---

## 📊 Phase 1 Archive: Synthetic Engineering Regression Suite

The Day 1–3 143-item synthetic evaluation (`golden_ground_truth.json`, `score_evaluator.py`, `S0`, `S2_adapted`) is retained **strictly as the Synthetic Engineering Regression Suite** for schema, determinism, clock-pinning, and zero-write verification (`8/8` pytest passing). It carries **zero validity** for agent superiority claims.

| System ID | System Name | Repository | Findings ($N$) | $TP$ | $FP$ | Precision ($P$) | Standard Recall ($R$) | $\text{Recall@10}_{\text{norm}}$ | $F_1$ | $\text{F1}_{\text{norm}}$ | Top-5 Hit ($T_5$) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | `Delgan/loguru` | 8 | 8 | 0 | 1.0000 | 0.1667 | 0.8000 | 0.2857 | 0.8889 | 1.0000 |
| **S0** | Heuristic Baseline | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 |
| **S0** | Heuristic Baseline | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| **S2** | `RepoKeeper` (adapted) | `Delgan/loguru` | 10 | 10 | 0 | 1.0000 | 0.2083 | 1.0000 | 0.3448 | 1.0000 | 0.8000 |
| **S2** | `RepoKeeper` (adapted) | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 |
| **S2** | `RepoKeeper` (adapted) | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
