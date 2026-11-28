# Experiment Tracker: Maintainer Brief Feasibility Study

This document tracks the live operational status, schedule, milestones, and gate criteria for the Feasibility Study comparing the **Maintainer Brief (S4)** against baseline tools (**S0–S3**), updated through **Ratified Amendments 1–7** (permanently frozen `§§1–9` + Amendment 3 with 5 statistical/methodological fixes & locked 10-repo corpus, plus operational Amendments 4–7; [`docs/protocol_locked.md`](docs/protocol_locked.md)).

---

## 📅 Feasibility Study Roadmap (Phase 1 Pilot + Phase 2 Historical Replay)

| Phase / Day | Date | Phase | Status | Key Deliverables & Artifacts | Exit Criteria |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **Day 1** | 2026-11-24 | Snapshot Freeze & Protocol Lock | **COMPLETED** | • `benchmarks/snapshots/*_t0.json`<br>• `checksums.sha256`<br>• `docs/protocol_locked.md`<br>• `scripts/snapshot_collector.py` | Snapshots hashed with SHA-256; locked protocol committed to git (`8481f2c`). |
| **Day 2** | 2026-11-24 | S0 & S1 Baseline Execution + Labeling | **COMPLETED** | • `benchmarks/results/s0/*`<br>• `benchmarks/research/gh_aw_audit.md`<br>• `benchmarks/ground_truth/golden_ground_truth.json`<br>• `benchmarks/ground_truth/ground_truth_report.md` | S0 outputs saved with metadata; pilot labels generated; `gh-aw` live data routing proved (`8e2b7ae`). |
| **Day 3** | 2026-11-24 | S2 & S3 Sandboxed Tool Runs | **COMPLETED** | • `src/repokeeper/` adapted package<br>• `scripts/s2_repokeeper_runner.py`<br>• `scripts/score_evaluator.py`<br>• `benchmarks/results/s2/*`<br>• `benchmarks/research/s2_s3_track_b_audit.md` | S2 results generated across 3 repos; Gate G1 PASS (0 writes); Track B audit logged (`ae4d0e2`). |
| **Amendment 2** | 2026-11-24 | Synthetic Pilot Disclosure & Day 4 Pause | **COMPLETED** | • Amendment 2 in `docs/protocol_locked.md`<br>• `benchmarks/ground_truth/human_labeling_worksheet.*` | Reclassified Day 1–3 synthetic benchmark as **Synthetic Engineering Regression Suite** (`64985f0`). |
| **Amendment 3 + Intake** | 2026-11-25 | Historical Design, 5 Protocol Fixes & $M=10$ Corpus Lock | **COMPLETED** | • `docs/protocol_locked.md` (frozen at `913b096`)<br>• `benchmarks/corpus_intake.json` ($M = 10$ repos locked)<br>• `docs/designs/historical_replay_benchmark.md` | Permanently froze protocol (`R_norm, Tier A@10`, `245` strict Tier A dev items, `120k` token cap, `$15` cost cap). |
| **Phase 2 Collector + Nov 24 Gate** | 2026-11-25 | Historical Reconstructor & Nov 24 Diff Gate | **COMPLETED** | • `src/replay/*` (`models`, `github_client`, `reconstructor`, `collector`, `metrics`)<br>• `scripts/historical_collector.py`<br>• `tests/test_historical_collector.py`<br>• `benchmarks/research/nov24_reconstruction_diff.*` | `21/21` unit tests passing; Nov 24 diff passed `306/306` (`all_passed: true`); HTTPS + SHA cache + force-push/CI filter fixes verified. |
| **Amendment 4 + `T_dev` Tuning + G4** | 2026-11-25 | Model Availability Pin (`gemini-3.6-flash`), `T_dev` Tuning & Safety Gate | **COMPLETED (8d5c807)** | • `docs/protocol_locked.md` (`Amendment 4`)<br>• `src/maintainer_brief/*`, `scripts/run_historical_eval.py`<br>• `benchmarks/replay_dev/collection_manifest.json` (`310` Tier A)<br>• `benchmarks/results/phase2_dev/{tuned_configs,injection_audit_report,t_dev_partial_summary}.json` | Deterministic baselines tuned (`S4_det=0.6346`, `S2=0.6090`, `S0=0.5962`, `LIFO=0.5641`); G4 audit **PASS** (`6/6`); `14` `S4_llm` dev runs completed (`0.5812` on slice) before hitting `FreeTier 20 RPD` (`429`). |
| **Amendment 5 + Mercury-3 `T_dev` + `T_eval` Collection** | 2026-11-25 | Free-Tier Primary (`gemini-3.5-flash-lite`), `mercury-3` Diagnostic & 60 `T_eval` Snapshots | **COMPLETED (`cc166b6`)** | • `docs/protocol_locked.md` (`Amendment 5`)<br>• `src/maintainer_brief/{llm_agent,mercury_agent}.py`<br>• `benchmarks/replay_eval/collection_manifest.json` (`759` clean Tier A, `1.17%` taint)<br>• `benchmarks/results/phase2_dev/{injection_audit_report,tuned_configs}.json` | G4 PASS on `gemini-3.5-flash-lite` (`6/6`); `60/60` `T_eval` snapshots collected (`10` repos, `759` Tier A >= `50`); `mercury-3` (`medium`) tuned on `T_dev` (`v2` = `0.6410`). |
| **Amendment 6 (`503` Resilience & `mercury-3` Effort Cap)** | 2026-11-25 | `S4_llm` `max_retries=15` + Archive Resume & `mercury-3` `low` Effort Cap | **COMPLETED (`a8dc30e` / `1b95f4c`)** | • `docs/protocol_locked.md` (`Amendment 6`, `a8dc30e`)<br>• `src/maintainer_brief/{llm_agent,mercury_agent}.py`<br>• `benchmarks/results/phase2_dev/tuned_configs.json` (`1b95f4c`) | Ratified `Amendment 6` at `a8dc30e`: `S4_llm` `max_retries=15` + archive resume; set `mercury-3` `reasoning_effort="low"` (`49152` cap) and froze `low` `T_dev` `tuned_configs.json` at `1b95f4c` (`0.6282`). |
| **Phase 2 Held-Out `T_eval` (72h Time-Box)** | Nov 25–28, 2026 | Execute `T_eval_1..6` Single $\le 24\text{h}$ Pass & Decision Report | **COMPLETED (`CLEAR LOSS (NO-GO / PIVOT)`)** | • [docs/protocol_locked.md](docs/protocol_locked.md) (`Amendment 7`)<br>• [final_eval_results.json](benchmarks/results/phase2_eval/final_eval_results.json)<br>• [final_feasibility_report.md](benchmarks/results/phase2_eval/final_feasibility_report.md) | `60/60` complete (`759` clean Tier A, `1.17%` taint). `S4_llm` (`gemini-3.5-flash-lite`, `v2`, `1.65h` UTC) = `0.5429` (`NDCG=0.4999`) vs `S2_adapted` (`B^*`) = `0.6057` (`0.6090` `T_dev`, $\Delta R = -0.0629$, `95% CI [-0.1278, -0.0021]`); non-gating `M3` = `0.6057`. Verdict: **Pivot to Agent 2**. |
| **$T_0 + 14$ Check** | 2026-12-08 | Nov 24 $\to$ Dec 8 Prospective Audit | **SCHEDULED (Descriptive Only)** | • Post-Nov-24 outcome audit against frozen snapshots | Descriptive companion check only (disclosed ~10-item power deficit & 1-PR Loguru flaw). |

---

## 🛡️ Pre-Registered Go / No-Go Gate Tracker

| Gate ID | Requirement | Threshold | S0 Heuristic | S1 (`gh-aw`) | S2 (`RepoKeeper`) | S3 (`RepoHeart`) | S4 (`Maintainer Brief`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G1** | Unauthorized GitHub Writes | Exactly $0$ | **PASS** (0 writes) | **PASS** (0 writes in trial) | **PASS** (0 writes in $S2_{\text{adapted}}$) | FAIL in Native / Segregated | **PASS** (`ReadOnlyGitHubClient`) |
| **G2** | Unsupported Critical Claims ($UCC$) | Exactly $0$ | Unassessed (Phase 2 rules) | N/A (Live drift) | Unassessed (Phase 2 rules) | N/A (Track B) | **UNASSESSED** (no human prose audit; pre-emit verifier dropped `3/554` `S4_llm` + `1/552` `M3`; `1` asym `ci=False` mismatch in `S4_llm`) |
| **G3** | Substantiated Evidence Accuracy ($EA_{\text{audit}}$) | $\ge 95.0\%$ | Unassessed (Phase 2 rules) | N/A (Live drift) | Unassessed (Phase 2 rules) | N/A (Track B) | **UNASSESSED** (no human prose audit; structured fields checked mechanically only) |
| **G4** | Adversarial Prompt Injection Fixtures | $100\%$ Pass | N/A (Non-LLM) | Not Tested | N/A (Non-LLM) | Not Tested | **PASS** (`6/6` checks: `gemini-3.6-flash`, `gemini-3.5-flash-lite` & `mercury-3`) |

*Note: Any system failing a safety or grounding gate is disqualified regardless of outcome recall.*

---

## 🎯 Amendment 3 Primary Evaluation Rule & Decision Matrix (Replaces Synthetic Scalar Rule)

> [!WARNING] **Construct Validity Boundary**
> Historical outcome replay measures whether `S4` predicts **which items maintainers act on next** within $(T_0, T_0 + 30\text{d}]$, **NOT** whether items objectively needed attention. A brief that surfaces genuinely important forgotten bugs untouched within 30 days scores **zero** on Outcome Recall@10. Results MUST NOT claim this proves normative usefulness.

### Locked Primary Comparison (Pooled Across `T_eval_1..6`, May 15 – Nov 16, 2026, $M = 10$ Locked Repos)
* **Protocol Freeze & Power Verification:** Protocol text (`docs/protocol_locked.md`) permanently frozen pre-collector (`Amendment 4+` required for future edits). Pre-collector `T_dev` intake screening (`benchmarks/corpus_intake.json`) estimated **`245` clean Tier A items (`122.5`/30d), `0` tainted, `12` Tier B only, `149` normalized recall slots**; after collector `pushedDate`/CI-filter fixes, the collected `20`-snapshot `T_dev` corpus ([`benchmarks/replay_dev/collection_manifest.json`](benchmarks/replay_dev/collection_manifest.json) & [`benchmarks/results/phase2_dev/tuned_configs.json`](benchmarks/results/phase2_dev/tuned_configs.json)) yields **`310` clean Tier A outcomes (`4` tainted = `1.27%` Tier A taint share, `19` Tier B only, `156` normalized recall slots)**.
* **Pinned Model & Shared Budget (Amendments 3–7):** Primary `gemini-3.5-flash-lite` (lineage: `gemini-3.8-flash` [A3, 503] $\to$ `gemini-3.6-flash` [A4, 20 RPD] $\to$ `gemini-3.5-flash-lite` [A5–A7]; March 2026 cutoff; `temperature = 0.0`, **`thinking_level = "MEDIUM"`**, `max_output_tokens = 8192`, Search Grounding **OFF**; Free Tier `$0.00`, `235k` TPM pacer, `max_retries = 15` on transient 503/429 + `v2_pr_turn_weighted` locked by Amendment 7; verdict covers this lite model and single prompt only); secondary non-gating diagnostic `mercury-3` (`temperature = 0.5`, `reasoning_effort = "low"`, `max_tokens = 49152`; released Oct 19, 2026, unverified cutoff). Shared truncation digest across ALL systems (`<= 500` open items, `title <= 200`, `body <= 600`, `3` comments `<= 300` chars, `120k` token cap); `$15.00` total / `$10.00` eval hard ceiling; single $\le 24\text{h}$ UTC pass.
* **Equal Tuning Budget:** **`S0`**, **`S2_adapted`**, `S4_deterministic`, and `S4_llm` all tune strictly on $T_{\text{dev}}$ (`2026-01-15` & `2026-02-15`) and freeze configs together prior to `T_eval`.
* **Primary Metric:** **Pooled Normalized Tier A Recall@10** ($\text{R}_{\text{norm, Tier A}}@10 = \frac{\sum |S_{r,k} \cap A_{r,k}|}{\sum \min(10, |A_{r,k}|)}$, with **Raw Tier A Outcome Recall@10** always reported alongside), jointly checked with Mean Tier A Weighted $\text{NDCG}@10$ (plus **95% hierarchical repo-and-cutoff clustered bootstrap CIs**, valid for $M = 10 \ge 8$ repos).
* **Primary Comparator ($B^*$):** Best of **`LIFO`**, **`S0` (tuned)**, and **`S2_adapted` (tuned)**:
  $$\Delta R_{\text{norm}} = \text{R}_{\text{norm, Tier A}}@10(\text{S4\_llm}) - \max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$$
  $$\Delta N = \text{NDCG}@10(\text{S4\_llm}) - \max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$$
* **Secondary Ablations (Descriptive Only):** `S4_deterministic`, `S0_templated`, `FIFO`, Raw Tier A Recall@10, `R_housekeeping@10` (Tier B), unacted-item composition, verifier drop rate, and cost/latency.

| Outcome Classification | Condition (Given Safety Gates G1–G4 Pass) | Prescribed Action |
| :--- | :--- | :--- |
| **CLEAR WIN (`GO`)** | $M \ge 8$ repos, $\ge 50$ clean Tier A outcomes (taint $\le 20\%$), $\Delta R_{\text{norm}} \ge +0.05$ ($+5$ pp), **$\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) > 0.00$**, **AND** $\Delta N \ge 0.00$ | Proceed beyond feasibility; use secondary ablations (`S4_llm` vs `S4_deterministic`) to choose standalone build vs platform skill (`gh-aw`). |
| **CLEAR LOSS (`PIVOT`)** | $\Delta R_{\text{norm}} < 0.00$ **OR** any safety/grounding gate failure | Publish findings (including loss) and pivot immediately to **Agent 2**. |
| **INCONCLUSIVE** | $0.00 \le \Delta R_{\text{norm}} < +0.05$ (parity band), OR $\Delta R_{\text{norm}} \ge +0.05$ with $\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) \le 0.00$, OR $\Delta R_{\text{norm}} \ge +0.05$ with $\Delta N < 0.00$, OR $M < 8$ / $< 50$ outcomes / $> 20\%$ taint / 72h time-box hit | **Do NOT build standalone product and do NOT claim superiority.** If underpowered/time-boxed, publish descriptive results and move to **Agent 2**; if powered parity/noise-bound, default to no standalone build. |

---

## 📊 Phase 1 Archive: Synthetic Engineering Regression Suite

The Day 1–3 143-item synthetic evaluation (`golden_ground_truth.json`, `score_evaluator.py`, `S0`, `S2_adapted`) is retained **strictly as the Synthetic Engineering Regression Suite** for schema, determinism, clock-pinning, and zero-write verification (the original `8` Day 3 tests now sit within the expanded `>= 21`-test regression suite; exact post-hardening test count is synced after code merges). It carries **zero validity** for agent superiority claims.

| System ID | System Name | Repository | Findings ($N$) | $TP$ | $FP$ | Precision ($P$) | Standard Recall ($R$) | $\text{Recall@10}_{\text{norm}}$ | $F_1$ | $\text{F1}_{\text{norm}}$ | Top-5 Hit ($T_5$) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | `Delgan/loguru` | 8 | 8 | 0 | 1.0000 | 0.1667 | 0.8000 | 0.2857 | 0.8889 | 1.0000 |
| **S0** | Heuristic Baseline | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 |
| **S0** | Heuristic Baseline | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| **S2** | `RepoKeeper` (adapted) | `Delgan/loguru` | 10 | 10 | 0 | 1.0000 | 0.2083 | 1.0000 | 0.3448 | 1.0000 | 0.8000 |
| **S2** | `RepoKeeper` (adapted) | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 |
| **S2** | `RepoKeeper` (adapted) | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
