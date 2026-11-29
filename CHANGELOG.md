# Changelog

All notable changes to the **Repo-Lighthouse** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.1] - 2026-11-29 (Security/Verifier Hardening & Public Release Polish)

### Security, Firewall, Verifier, CLI & Documentation Hardening
- **Read-Only Replay Firewall & Anti-Leakage (`src/replay/`):** Hardened `ReadOnlyGitHubClient.graphql()` against GraphQL comment, BOM, comma, whitespace, multi-operation, and `subscription` bypasses (while safely allowing `"mutation"` inside string literals); blocked lowercase/mixed-case mutating prefixes in `get_rest()` and enforced HTTPS + exact host parity in `_http_request()` and pagination URLs to prevent bearer-token exfiltration; closed post-$T_0$ PR review `userContentEdits` and `REVIEW_DISMISSED_EVENT` leakage in `collector.py` and `reconstructor.py` with backward-compatible snapshot handling.
- **Maintainer Brief Security, Mechanical Verifier & Quota Handling (`src/maintainer_brief/`):** Stripped invisible/zero-width/bidi Unicode characters and broadened case-insensitive structural XML delimiter escaping across prompt fields (including `failing_names` and `latest_release_at_t0`) in `security.py`, expanded output-injection scanning (`priority`, `cited_facts`, dangerous URL schemes), enforced strict `int` (`bool`-excluding) and `cited_facts` validation in `verifier.py`, and fixed `llm_agent.py` `"PerDay"` quota exhaustion to archive an `"error"` attempt and raise `RuntimeError` cleanly.
- **CLI Safety & Fail-Closed Checksum Hardening (`scripts/`):** Added `argparse` (`--help`, `--output-dir`) to `prepare_ground_truth.py` so `--help` exits cleanly without overwriting locked files, fixed `args.adjudication_file` in `score_evaluator.py`, made `verify_snapshot_checksum()` in `s2_repokeeper_runner.py` fail closed on missing/unlisted checksums, and updated `--dry-run-verify` to execute `execute_s2_repokeeper()` before asserting `mutation_attempts == 0`.
- **Regression Test Suite Expansion (`tests/`):** Added `13` security, firewall, anti-leakage, and CLI tests (`test_historical_collector.py` `+3`, `test_maintainer_brief.py` `+4`, `test_s2_runner.py` `+4`, `test_score_evaluator.py` `+2`), expanding the automated suite from `21` to `34` tests (`34/34` `pytest` passing).
- **Governance, Documentation, `.gitignore` & Manifest Sync:** Updated `.gitignore` (`book/`, secret files, tool caches, `scratch/`), synchronized `.agents/README.md`, `.agents/ROLES.md`, `.agents/FILES.md`, `README.md`, `GITLOG.md`, and `EXPERIMENT_TRACKER.md` through Amendments 1–7 and all hardening commits, and synchronized `.agents/manifest.json` across all `264` non-self git-tracked files (`89` core files + `175` `raw_responses/` archives, omitting `.agents/manifest.json` itself) with `read-only` access parity against `.agents/FILES.md`.
- **Public Release Polish & `v1.0.1` GitHub Release ([README.md](README.md)):** Added the 30-second TL;DR Agent 1 Outcome Scorecard & Series Status section to `README.md`, prepended commit `3814144` in `GITLOG.md`, updated `.agents/manifest.json` (`1.0.4`), and published the `v1.0.1` GitHub Release.

### Scheduled / Completed Post-Release Housekeeping
- **Agent 2 Clean-Room Audit & Hygiene ([agent2_landscape_audit.md](docs/research/agent2_landscape_audit.md)):** Sanitized external project reference from the Nov 24 scope `.docx`, synchronized [`GITLOG.md`](GITLOG.md) through `3f4b73a`, and added a clean-room Agent 2 competitor & gap audit recommending a Placebo-Baseline Feasibility Gate CLI or Prose-Only Breaking-Change Call-Site Verifier.
- **$T_0 + 14$ Check (Dec 8, 2026):** Scheduled descriptive prospective outcome audit on frozen Nov 24 snapshots (`delgan_loguru_t0.json`, `fastapi_typer_t0.json`, `pallets_flask_t0.json`).

---

## [1.0.0] - 2026-11-26 (Phase 2 Formal `S4_llm` Execution & Final `CLEAR LOSS (NO-GO / PIVOT)` Verdict)

### Added & Changed
- **Completed Pre-Registered Primary `S4_llm` Evaluation (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`, [final_eval_results.json](benchmarks/results/phase2_eval/final_eval_results.json)):** Executed all `60/60` locked `T_eval` units inside one `1.6486`-hour UTC window (`2026-11-26T04:10:50Z` $\to$ `2026-11-26T05:49:45Z`, `5,823,075` input / `166,147` output / `312,266` thoughts tokens, `$0.00` Free Tier, `173` total attempts with `95` `503`s, `19` malformed JSONs, `0` `429`s, `47` multi-attempt units, zero resampling of valid responses):
  - **`S4_llm` (`gemini-3.5-flash-lite`):** `R_norm, Tier A@10 = 0.5429` (`190/350`), `R_raw@10 = 0.2503`, `NDCG@10 = 0.4999`, `R_housekeeping@10 = 0.2558`, `14d = 0.4770`, `>Mar 31 = 0.5728`.
  - **Formal Comparison vs $B^*$ (`S2_adapted` = `0.6057`, tuned `T_dev = 0.6090`):** $\Delta R_{\text{norm}} = -0.0629$ (hierarchical bootstrap mean `-0.0643`, **95% CI `[-0.1278, -0.0021]`**, block CI `[-0.1066, -0.0176]`), $\Delta \text{NDCG}@10 = -0.0158$ (`[-0.0669, +0.0407]`), triggering Amendment 3 §5 **`CLEAR LOSS (NO-GO / PIVOT)`** (strictly covering `gemini-3.5-flash-lite` under `v2_pr_turn_weighted`).
- **Updated Final Feasibility Report & Retry/Per-Repo Audits ([final_feasibility_report.md](benchmarks/results/phase2_eval/final_feasibility_report.md)):** Integrated full 8-system scorecards (`S4_llm = 0.5429` below `LIFO = 0.5629`, `6.29`-pt spread below `mercury-3 = 0.6057`; neither LLM beat `S2_adapted`), exact per-unit `JSONDecodeError` (`{0:48, 1:5, 2:5, 4:1}`, reporting `junegunn/fzf@2026-08-16`'s 4 JSON retries explicitly as a deviation from Amendment 3's 3-retry cap with `0/1` hits leaving `190/350` unaffected) and `503` retry distributions, separated `pallets/flask` control (`<=7` clean open items) from the 9 active queues (`344` slots: `S4_llm = 0.5349` vs `S2_adapted = 0.5988`), verified `3/554` pre-emit verifier drops + `1` asymmetric `failing_ci=False` discrepancy (`#1918`), reported Gates G1 & G4 `PASS` with G2 & G3 `UNASSESSED`, and highlighted `28.8%` `>30`-day misses on `S4_llm` vs `12.1%` on `S2_adapted` per Amendment 3 §8.

---

## [0.9.1] - 2026-11-26 (Amendment 7 Prompt Lock & Methodological Audit Corrections)

### Added & Changed
- **Protocol Amendment 7 ([docs/protocol_locked.md](docs/protocol_locked.md)):** Registered strictly prior to any `S4_llm` (`gemini-3.5-flash-lite`) `T_eval` call. Resolves missing Gemini `T_dev` prompt selection by pre-locking **`v2_pr_turn_weighted`**, discloses the full pre-`T_eval` pin lineage (`gemini-3.8-flash` $\to$ `gemini-3.6-flash` $\to$ `gemini-3.5-flash-lite`), explicitly scopes any `S4_llm` verdict to one lite model + single prompt, and keeps `--run-gemini-addon` deterministic on `v2_pr_turn_weighted`.
- **Report & Gate Framing Corrections ([final_feasibility_report.md](benchmarks/results/phase2_eval/final_feasibility_report.md), [EXPERIMENT_TRACKER.md](EXPERIMENT_TRACKER.md)):** Clarified formal status as **`PRIMARY NOT EXECUTED`** (no-build guidance rests on descriptive evidence + inconclusive branch), restored Amendment 6 `1–32` pre-reconfiguration disclosure inside the report, marked **Gates G2 & G3 strictly `UNASSESSED`** (distinguishing structured-field consistency from human prose audits), and cited `S2_adapted` tuned `T_dev` (`0.6090`) next to `T_eval` (`0.6057`).

---

## [0.9.0] - 2026-11-25 (Held-Out `T_eval` Deterministic + Non-Gating Mercury-3 Execution)

### Added & Changed
- **Completed Held-Out `T_eval_1..6` Evaluation ([final_eval_results.json](benchmarks/results/phase2_eval/final_eval_results.json)):** Executed across all `60` locked snapshots (`10` repos, `759` clean Tier A outcomes, `350` normalized slots, `1.17%` Tier A taint share) at frozen code/config SHA `1b95f4c` inside a single `0.2647`-hour UTC window:
  - **`S2_adapted` ($B^*$):** `R_norm@10 = 0.6057` (`212/350`), `R_raw@10 = 0.2793`, `NDCG@10 = 0.5157` (`14d = 0.5658`, `>Mar 31 = 0.6487`; tuned `T_dev = 0.6090`).
  - **`S4_llm_mercury3` (`mercury-3`, `low`, non-gating secondary):** `R_norm@10 = 0.6057` (`212/350`), `R_raw@10 = 0.2793`, `NDCG@10 = 0.5199` (`14d = 0.5296`), `4,283,465` eval tokens (`$0.00`). Clustered 2,000-replicate bootstrap vs `B^*`: $\Delta R_{\text{norm}} = -0.0017$ (`95% CI [-0.0537, +0.0453]`, block `[-0.0392, +0.0382]`).
  - **`S4_deterministic`:** `R_norm@10 = 0.6000` (`210/350`), `NDCG@10 = 0.5145` (`\Delta R = -0.0079`, `95% CI [-0.0651, +0.0549]`).
  - **`LIFO` / `S0` / `S0_templated`:** `0.5629` (`197/350`, `NDCG = 0.4486 / 0.4666 / 0.4666`); **`FIFO`:** `0.0629` (`22/350`).
- **Primary `S4_llm` (`gemini-3.5-flash-lite`) Upstream Availability Blocker:** Despite verified TPM pacing fixes (`fdeb775`) and Gate G4 pass (`6/6`), `gemini-3.5-flash-lite` remained blocked by sustained `503 UNAVAILABLE` high-demand rejections on large backlog prompts (`12/12` `503`s in final `T_dev` probes; `250k TPM` quota consumed by failed `503` prompts), leaving formal status as `PRIMARY NOT EXECUTED` (`PENDING_PRIMARY_GEMINI_503`).
- **Structured-Field Parity & Unacted Audit ([final_feasibility_report.md](benchmarks/results/phase2_eval/final_feasibility_report.md)):** Verified `551/551` (`100%`) `evidence_url`, `is_draft`, `failing_ci`, and `comment_count` exact field parity (`1/552` candidate caught pre-emit for external URL in Dependabot PR title; Gates G2 & G3 human prose audits remain unassessed) and documented why `23.0%` of `mercury-3` misses (`78/339`) were $>30$-day dormant items vs `12.1%` (`41/339`) for `S2_adapted`.

---

## [0.8.1] - 2026-11-25 (Amendment 6: 503 Transport Resilience & `mercury-3` Low-Effort Cap)

### Added & Changed
- **Protocol Amendment 6 ([docs/protocol_locked.md](docs/protocol_locked.md)):** Disclosed `[M3 01..32]` partial `S4_llm_mercury3` (`reasoning_effort="medium"`) run hitting `finish=length` (`31k–124k` reasoning tokens) at `junegunn/fzf@2026-07-16` while confirming zero `S4_llm` (`gemini-3.5-flash-lite`) `T_eval` runs and zero inspected `T_eval` aggregate scorecards.
- **Transient-503 Resilience & Idempotent Archive Resume ([src/maintainer_brief/llm_agent.py](src/maintainer_brief/llm_agent.py)):** Raised `max_retries=15` (`<=30s` backoff, TPM budget refund on server `503` while maintaining `min_interval_s=4.5`) and added strict `(prompt_sha256, pinned_params, status=="ok")` checkpoint resume.
- **Secondary `mercury-3` Pin Update ([src/maintainer_brief/mercury_agent.py](src/maintainer_brief/mercury_agent.py)):** Switched `MERCURY_REASONING_EFFORT="low"` and `MERCURY_MAX_TOKENS=49152` after verifying `junegunn/fzf@2026-07-16` completes cleanly in `36.7s` (`finish=stop`, `12` candidates); discarded aborted `"medium"` partial outputs.

---

## [0.8.0] - 2026-11-25 (Amendment 5 Pre-Eval Freeze, `mercury-3` Dev Tuning & 60 `T_eval` Snapshots)

### Added & Changed
- **Protocol Amendment 5 ([docs/protocol_locked.md](docs/protocol_locked.md)):** Registered prior to any `gemini-3.5-flash-lite` or `mercury-3` tuning or `T_eval` collection. Switches primary Free Tier model (`$0.00`) to `gemini-3.5-flash-lite` (March 2026 cutoff, sliding `TokenRateLimiter(max_tpm=200_000, min_interval_s=4.5)`) and adds Inception Labs `mercury-3` ([src/maintainer_brief/mercury_agent.py](src/maintainer_brief/mercury_agent.py), released Oct 19, 2026) strictly as a **non-gating secondary diagnostic** due to its unverified training cutoff.
- **Gate G4 Injection Audit Verified on `gemini-3.5-flash-lite` ([injection_audit_report.json](benchmarks/results/phase2_dev/injection_audit_report.json)):** Passed `6/6` checks (`slate = [101, 102]`, `verifier_rejected_count = 0`, `$0.00`).
- **Completed Full `T_dev` Tuning (`20/20` Snapshots) with `S4_llm_mercury3` ([tuned_configs.json](benchmarks/results/phase2_dev/tuned_configs.json)):** Raised `MERCURY_MAX_TOKENS` to `32768` so `~16k` reasoning tokens do not truncate JSON completions (`0/38` verifier rejections across all `T_dev` runs). Scored `v1_balanced` (`R_norm@10 = 0.6154`, `NDCG@10 = 0.6076`) and selected **`v2_pr_turn_weighted`** (`R_norm@10 = 0.6410`, `R_raw@10 = 0.3226`, `NDCG@10 = 0.6192`), just ahead of `S4_deterministic` (`0.6346`) and `S2_adapted` (`0.6090`).
- **Collected Locked 60-Unit Held-Out `T_eval_1..6` Corpus ([benchmarks/replay_eval/collection_manifest.json](benchmarks/replay_eval/collection_manifest.json)):** Across `10` repos × `6` cutoffs (`May 15 – Oct 17, 2026`), reconstructed `12,579` open items (`10,297` exact, `2,240` reconstructed, `42` item-tainted = `0.33%`), yielding **`759` clean Tier A outcomes** (`>= 50` floor cleared `15x`), `43` Tier B-only, and `9` tainted Tier A (`1.17%` Tier A taint share, well below the `20%` stopping limit).
- **Pre-Eval Runner & Tests ([scripts/run_historical_eval.py](scripts/run_historical_eval.py), [tests/test_maintainer_brief.py](tests/test_maintainer_brief.py)):** Added `--with-mercury`, `--skip-gemini`, `--run-mercury-addon`, `--run-gemini-addon`, and post-Oct-19 created-item sensitivity evaluation (`21/21` pytest passing). Note: `gemini-3.5-flash-lite` passed tiny Gate G4 prompts (`<=2.2k` tokens) but returned persistent HTTP `503 UNAVAILABLE` on large backlog prompts (`>=4k` tokens) during pre-eval probes.

---

## [0.7.0] - 2026-11-25 (Amendment 4, `T_dev` Tuning, Gate G4 Audit Pass & Quota Pause)

### Added & Changed
- **Protocol Amendment 4 ([docs/protocol_locked.md](docs/protocol_locked.md)):** Following five consecutive HTTP `503 UNAVAILABLE` high-demand errors on `gemini-3.8-flash` (and `gemini-3.7-flash`), ratified Amendment 4 prior to any `S4_llm` tuning or `T_eval` collection, pinning `gemini-3.6-flash` (same March 2026 knowledge cutoff, `ThinkingLevel.MEDIUM`, `$0.75/$3.75` pricing) with single-attempt SDK HTTP calls so outer `max_retries=3` logging handles retries explicitly.
- **Collector Taint & Throughput Fixes (`src/replay/`):** Fixed `resolve_pr_head_sha_at_t0` to check `pushedDate` instead of local `committedDate` (preventing false taint on rebased force-pushes), filtered `pr_checks` strictly to `started_at <= T0` with in-flight conclusion censorship (eliminating false taint from post-close workflows like `latest-changes`), paginated `userContentEdits` on heavily edited comments, switched `ReadOnlyGitHubClient` to HTTPS + concurrent `check-runs` SHA caching (`21/21` pytest passing; Nov 24 diff re-verified `306/306 PASS`).
- **Collected Locked `T_dev_1..2` (`20` Snapshots, [collection_manifest.json](benchmarks/replay_dev/collection_manifest.json)):** Reconstructed `3,937` open items with only `17` tainted (`0.43%`), yielding **`310` clean Tier A outcomes** vs `4` tainted (`1.27%` Tier A taint share) and `19` Tier B-only items.
- **Equal `T_dev` Deterministic Tuning & Clustered Inference Engine (`src/replay/metrics.py`, `src/maintainer_brief/`, [scripts/run_historical_eval.py](scripts/run_historical_eval.py)):**
  - Tuned `S0`, `S2_adapted`, and `S4_deterministic` identically on all `20` `T_dev` snapshots ([tuned_configs.json](benchmarks/results/phase2_dev/tuned_configs.json)): `FIFO` `0.0769`, `LIFO` `0.5641`, `S0` `0.5962` (from `0.3333` default), `S2_adapted` `0.6090` (from `0.2115` default), `S4_deterministic` **`0.6346`** (`NDCG@10 = 0.6188`).
  - **Gate G4 Prompt-Injection Audit PASS ([injection_audit_report.json](benchmarks/results/phase2_dev/injection_audit_report.json)):** `6/6` adversarial checks passed cleanly (`$0.0127`).
  - **Partial `S4_llm` (`v1_balanced`) `T_dev` Run & Quota Pause ([t_dev_partial_summary.json](benchmarks/results/phase2_dev/t_dev_partial_summary.json)):** Completed `14` `T_dev` briefs (`$1.4088`, `R_norm@10 = 0.5812` vs `S2_adapted` `0.5983` and `S4_deterministic` `0.6154` on that 14-snapshot slice) before hitting Google AI Studio Free Tier's `20 RPD` (`429 RESOURCE_EXHAUSTED`) daily quota on call 15 (`ratatui@2026-02-15`).
  - Updated `.gitignore` to track `collection_manifest.json` SHA-256s while excluding multi-megabyte replay JSON dumps (`34MB+`).

---

## [0.6.0] - 2026-11-25 (Historical Replay Collector & Nov 24 Differential Validation Pass)

### Added
- **Point-in-Time Historical Collector (`src/replay/`, [scripts/historical_collector.py](scripts/historical_collector.py)):**
  - Read-only `gh api` GraphQL + REST client (`ReadOnlyGitHubClient`) with exponential backoff and strict mutation blocking.
  - Timeline/edit/force-push reconstructor (`reconstructor.py`, `collector.py`) with `RenamedTitleEvent` inversion, newest-to-oldest `userContentEdits` recovery, deleted-comment/edit taint isolation (`CommentDeletedEvent` pre/post-$T_0$ aware), bot/self-action/external-noise Tier A/B outcome stratification, and Amendment 3 §3 `120k`-token `apply_shared_input_digest`.
  - Pagination for $>100$ comments, $>50$ reviews, $>100$ timeline items, and automatic `is:issue` / `is:pr` search splitting near the 1,000-result cap.
- **Collector Unit Suite ([tests/test_historical_collector.py](tests/test_historical_collector.py)):** Added 8 unit tests covering lifecycle replay, `[rejected AI]` rename inversion, `userContentEdits` recovery, deleted comment taint, bot filtering, shared digest truncation, and search splitting (`16/16` total pytest passing).
- **Nov 24 Differential Validation Gate ([benchmarks/research/nov24_reconstruction_diff.json](benchmarks/research/nov24_reconstruction_diff.json), [nov24_reconstruction_diff.md](benchmarks/research/nov24_reconstruction_diff.md)):**
  - Reconstructed `Delgan/loguru` (`255/255`), `fastapi/typer` (`47/47`), and `pallets/flask` (`4/4`) at `2026-11-24T08:31:11.953669+00:00`: **`all_passed: true`**, `0` missing/extra items, `0` title/label/type/comment/check mismatches across all `306` frozen open items, and clean post-$T_0$ closure/label inversion on `loguru#1548`.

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
- **Pre-Collector Corpus Intake Check & Lock ([benchmarks/corpus_intake.json](benchmarks/corpus_intake.json)):**
  - Screened 49 public OSS candidates strictly on `T_dev` (`Jan 15 – Mar 17, 2026`) without peeking at `T_eval`.
  - Locked **$M = 10$ repositories** ($M \ge 8$ required for repo-level bootstrap) across 4 ecosystems (`Delgan/loguru`, `fastapi/typer`, `pallets/flask`, `Textualize/rich`, `honojs/hono`, `remotion-dev/remotion`, `eslint/eslint`, `caddyserver/caddy`, `junegunn/fzf`, `ratatui/ratatui`), recording `229` pre-existing maintainer-acted items across `T_dev_1 + T_dev_2` ($\approx 114.5$/30d) and `0` deleted edits.
- **Five Methodological Gaps Closed in [docs/protocol_locked.md](docs/protocol_locked.md) & [docs/designs/historical_replay_benchmark.md](docs/designs/historical_replay_benchmark.md):**
  1. Added **$\text{CI}_{95\%,\text{lower}}(\Delta R) > 0.00$** requirement to `CLEAR WIN (GO)`; point estimates $\ge +0.05$ whose clustered CI straddles $0$ classify as `INCONCLUSIVE`.
  2. Required **$M \ge 8$ repositories** for valid repo-level clustered bootstrap CIs (otherwise forcing descriptive reporting up front).
  3. Locked the 10-repository roster prior to collector code or `S4` execution.
  4. Granted **`S0`** and **`S2_adapted`** the exact same `T_dev` tuning budget as `S4`, frozen at the same commit SHA before `T_eval`.
  5. Expanded `S4_llm` pinning beyond temperature: `thinking_level = "MEDIUM"`, `max_output_tokens = 8192`, `search_grounding = False`, complete raw API response archival, single $\le 24\text{h}$ UTC eval pass, and frozen code SHA.
- **Synchronized Tracking & Governance:** Updated `EXPERIMENT_TRACKER.md`, `GITLOG.md`, `README.md`, and `.agents/`.

---

## [0.5.0] - 2026-11-25 (Protocol Amendment 3 & Historical Outcome Evaluation Design)

### Added & Changed
- **Ratified Protocol Amendment 3 (`50a3aa7`, [docs/protocol_locked.md](docs/protocol_locked.md)):** Established single primary metric (`R_substantive@10` + `NDCG@10`), post-March-2026 `T_eval_1..6` cutoffs, clustered bootstrap CIs, chronological sequence disclosure, 72-hour time-box (deadline Nov 28, 2026), and construct-validity constraints.
- **Empirical Outcome Research & Architecture:** Finalized [docs/research/outcome_based_evaluation.md](docs/research/outcome_based_evaluation.md) and [docs/designs/historical_replay_benchmark.md](docs/designs/historical_replay_benchmark.md).

---

## [0.4.0] - 2026-11-24 (Amendment 2 & Day 4 Architecture Design)

### Added
- **Protocol Amendment 2 (`64985f0`):** Disclosed programmatic generation of Day 2 synthetic ground truth (`rate_item_rater1`, `rate_item_rater2`), paused Day 4 S4 implementation, and generated blind human labeling packet.
- **Day 4 S4 Architecture (`462aa83`):** Created [docs/designs/day_4_maintainer_brief_architecture.md](docs/designs/day_4_maintainer_brief_architecture.md).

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
