# Phase 2 Feasibility Study Final Report: Historical Outcome Replay (`T_eval_1..6`)

**Date:** November 25, 2026  
**Frozen Evaluation Code SHA:** [`1b95f4cd9fa5bc5452fd0934fe896bc2fe205502`](../../scripts/run_historical_eval.py)  
**Governed By:** [`docs/protocol_locked.md`](../../docs/protocol_locked.md) (§§1–9, Amendments 1–6)  
**Primary Result Bundle:** [`benchmarks/results/phase2_eval/final_eval_results.json`](final_eval_results.json)  

> [!IMPORTANT] **Construct Validity & Scope Disclosure (Amendment 3 §8)**  
> Historical outcome replay measures whether a triage system **predicts which currently open items maintainers will act on next** within $(T_0, T_0 + 30\text{d}]$, **not** whether items objectively needed attention. Under real OSS capacity constraints, a brief highlighting neglected or stale bugs left untouched for 30 days scores **zero** on Outcome Recall@10. Furthermore, because all $M = 10$ study repositories were selected for observable responsiveness ($\ge 12$ actions in `T_dev`), findings generalize only to **active, moderately sized ($\le 450$ open items) GitHub OSS projects with Actions CI**.

---

## 1. Executive Verdict & Operational Disclosure

* **Protocol Classification:** **`INCONCLUSIVE (Primary Gemini-3.5-Flash-Lite Endpoint Blocked by Sustained Upstream HTTP 503; Complete 6-Baseline + Secondary LLM Evaluation Completed)`** (`decision.verdict = PENDING_PRIMARY_GEMINI_503`).
* **Primary Model (`S4_llm`, `gemini-3.5-flash-lite`, verified March 2026 cutoff):** Passed Gate G4 adversarial prompt-injection audit (`6/6` checks, `$0.00`) and completed `2` `T_dev` runs (`caddyserver/caddy` `T_dev_1` in `16` attempts, `T_dev_2` in `6` attempts), but sustained ~`85–95%` HTTP `503 UNAVAILABLE` high-demand rejections on real backlog prompts (`>15k` tokens) across `10:32–21:10 IST` (also blocking `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.6-flash` [`20 RPD` Free Tier limit + `503`], `gemini-3.5-flash`, and `gemini-3.1-flash-lite`). Because Google Free Tier counts failed `503` requests toward `250,000 TPM`, large-backlog calls required `3–8` minutes per completed unit (`12/12` consecutive `503`s in post-eval `T_dev` probes), triggering Amendment 3 §7 descriptive reporting (`scripts/run_historical_eval.py --run-gemini-addon` remains frozen and ready if capacity recovers before November 28, 2026).
* **Key Quantitative Takeaway (Even With Unverified-Cutoff Secondary LLM):** Across all **60 held-out `T_eval` units** ($M = 10$ repos × `6` cutoffs, **`759` clean Tier A outcomes**, `1.17%` Tier A taint share), **tuned deterministic `S2_adapted` ($B^*$) scored $\text{R}_{\text{norm, Tier A}}@10 = 0.6057$ (`212/350` hits, $\text{NDCG}@10 = 0.5157$)** — **tying `S4_llm_mercury3` identically on recall ($\text{R}_{\text{norm}} = 0.6057$, `212/350`, $\text{NDCG}@10 = 0.5199$)**! Under 2,000-replicate two-level `(repo -> cutoff)` clustered bootstrapping, `S4_llm_mercury3 - B^*` yields $\Delta R_{\text{norm}} = -0.0017$ (**95% CI `[-0.0537, +0.0453]`**, block CI `[-0.0392, +0.0382]`). Notably, even with an unverified October 19, 2026 model release date, the upper bound of `mercury-3`'s 95% CI (`+0.0453`) stays **below the pre-registered `+0.05` (`+5` pp) `GO` threshold**, while losing to `S2_adapted` on 14-day immediacy (`0.5296` vs `0.5658`).

---

## 2. Corpus Integrity & Stopping-Rule Checks (`T_eval_1..6`)

* **Windows:** `2026-05-15`, `2026-06-15`, `2026-07-16`, `2026-08-16`, `2026-09-16`, `2026-10-17` (one empty clean backlog: `pallets/flask@2026-05-15T00:00:00Z`; `59` non-empty units).
* **Item Reconstruction (`collection_manifest.json`):** `12,579` open items reconstructed (`10,297` exact, `2,240` timeline/edit-reconstructed, `42` item-tainted = `0.33%`).
* **Tier A Outcome Power:** **`759` clean Tier A outcomes** (`350` normalized `min(10, |A|)` recall slots), clearing the `>= 50` floor by `15.2x`, plus `43` Tier B-only items and `9` tainted Tier A outcomes (**`1.17%` Tier A taint share** $\ll 20\%$ threshold).
* **Execution Window (`S4_llm_mercury3`):** `2026-11-25T15:19:31Z` $\to$ `2026-11-25T15:35:24Z` (**`0.2647` hours**, strictly inside the $\le 24\text{h}$ UTC pass rule; `4,283,465` total eval tokens across `59` non-empty calls; mean `62,734` prompt / `9,867` completion tokens; mean latency `15.87s`; `$0.00` Free Tier).

---

## 3. Held-Out `T_eval` Scorecard (All Systems, Pooled 30-Day Horizon)

| System | Role | $\text{R}_{\text{norm, Tier A}}@10$ | Hits / Slots | $\text{R}_{\text{raw, Tier A}}@10$ | $\text{NDCG}@10$ | $\text{R}_{\text{housekeep}}@10$ | $T_{\text{dev}}$ $\text{R}_{\text{norm}}@10$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S2_adapted`** *(tuned $B^*$)* | **Primary Comparator ($B^*$)** | **`0.6057`** | `212 / 350` | **`0.2793`** | `0.5157` | `0.1628` | `0.6090` |
| **`S4_llm_mercury3`** *(non-gating)* | Secondary LLM (`mercury-3`, `low`) | **`0.6057`** | `212 / 350` | **`0.2793`** | **`0.5199`** | `0.1163` | `0.6282` |
| **`S4_deterministic`** | Ablation (14 tuned features) | `0.6000` | `210 / 350` | `0.2767` | `0.5145` | `0.1395` | **`0.6346`** |
| **`LIFO`** | Recency Baseline | `0.5629` | `197 / 350` | `0.2596` | `0.4486` | `0.1628` | `0.5641` |
| **`S0`** *(tuned)* | Heuristic Baseline | `0.5629` | `197 / 350` | `0.2596` | `0.4666` | `0.1860` | `0.5962` |
| **`S0_templated`** | Prose-only Template Ablation | `0.5629` | `197 / 350` | `0.2596` | `0.4666` | `0.1860` | `0.5962` |
| **`FIFO`** | Oldest-Item Floor | `0.0629` | `22 / 350` | `0.0290` | `0.0498` | `0.0233` | `0.0769` |
| **`S4_llm`** *(`gemini-3.5-flash-lite`)* | **Primary Decision Model** | *503 Blocked* | — | — | — | — | *2/20 dev ok* |

---

## 4. Clustered Bootstrap Inference ($M = 10$ Repos, $B = 2,000$, Seed `20261125`)

| Comparison | Hierarchical `(repo -> cutoff)` $\Delta R_{\text{norm}}$ [`CI_95%`] | Block `(repo, cutoff)` Sensitivity [`CI_95%`] | Hierarchical $\Delta \text{NDCG}@10$ [`CI_95%`] |
| :--- | :---: | :---: | :---: |
| **`S4_deterministic` vs $B^*$ (`S2_adapted`)** | `-0.0079` `[-0.0651, +0.0549]` | `-0.0063` `[-0.0436, +0.0323]` | `-0.0015` `[-0.0367, +0.0448]` |
| **`S4_llm_mercury3` vs $B^*$ (`S2_adapted`)** | `-0.0017` `[-0.0537, +0.0453]` | `+0.0002` `[-0.0392, +0.0382]` | `+0.0050` `[-0.0418, +0.0547]` |
| **`S4_llm_mercury3` vs `S4_deterministic`** | `+0.0062` `[-0.0573, +0.0698]` | `+0.0065` `[-0.0349, +0.0500]` | `+0.0065` `[-0.0600, +0.0682]` |
| **`S4_llm_mercury3` vs `LIFO`** | `+0.0406` `[-0.0285, +0.1056]` | `+0.0429` `[+0.0055, +0.0816]` | `+0.0716` `[+0.0183, +0.1316]` |
| **`S4_llm_mercury3` vs `S0`** | `+0.0460` `[-0.0089, +0.1186]` | `+0.0434` `[+0.0000, +0.0899]` | `+0.0560` `[-0.0179, +0.1496]` |
| **`S4_llm_mercury3` vs `FIFO`** | `+0.5400` `[+0.4232, +0.6401]` | `+0.5427` `[+0.4694, +0.6123]` | `+0.4684` `[+0.3466, +0.5719]` |

*(Note: Why did `S2_adapted` jump from `0.2115` untuned on `T_dev` to `0.6057` on `T_eval`? Equal `T_dev` coordinate tuning set `stale_days_threshold=0`, `active_pr_weight=95.0`, `ci_failure_weight=80.0`, and `recency_decay_per_day=4.0`, producing a mean `83.05%` top-10 overlap with `LIFO` while elevating active PRs ahead of noise.)*

---

## 5. Sensitivity Slices, Per-Repo & Cutoff Breakdowns

### A. Horizon & Anti-Memorization Created-After Slices

| Sensitivity Slice | Norm Slots | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **14-Day Immediacy (`window=14d`)** | `304` | `0.5066` | `0.5164` | **`0.5658`** *(NDCG `0.4738`)* | `0.5625` *(NDCG `0.4723`)* | `0.5296` *(NDCG `0.4518`)* |
| **Post-March Cutoff (`created > 2026-03-31`)** | `316` | `0.5949` | `0.6044` | **`0.6487`** *(NDCG `0.5771`)* | `0.6424` *(NDCG `0.5556`)* | `0.6424` *(NDCG `0.5582`)* |
| **Post-Oct-19 Slice (`created > 2026-10-19`)** | `0` *(max $T_0=$ Oct 17)* | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |

### B. Per-Repository `R_norm, Tier A@10` (`T_eval_1..6` Pooled per Repo)

| Repository | Norm Slots | Raw Clean Tier A | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `caddyserver/caddy` | `60` | `184` | `0.5833` | `0.5333` | `0.5333` | `0.5167` | **`0.6000`** |
| `eslint/eslint` | `60` | `147` | `0.6500` | `0.6667` | `0.6833` | `0.6500` | **`0.7000`** |
| `honojs/hono` | `60` | `135` | `0.4667` | `0.6000` | `0.6167` | `0.6167` | **`0.6333`** |
| `remotion-dev/remotion` | `60` | `107` | `0.4000` | `0.5000` | `0.4833` | **`0.6167`** | `0.5000` |
| `ratatui/ratatui` | `51` | `102` | `0.6275` | `0.5882` | **`0.6471`** | `0.6275` | `0.5882` |
| `fastapi/typer` | `21` | `34` | `0.4762` | `0.4762` | **`0.5238`** | `0.4286` | `0.4762` |
| `junegunn/fzf` | `16` | `16` | **`0.6875`** | `0.2500` | **`0.6875`** | `0.6250` | `0.6250` |
| `Delgan/loguru` | `14` | `26` | **`0.8571`** | `0.7857` | **`0.8571`** | `0.6429` | `0.7143` |
| `pallets/flask` | `6` | `6` | **`1.0000`** | `0.6667` | **`1.0000`** | **`1.0000`** | **`1.0000`** |
| `Textualize/rich` | `2` | `2` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |

### C. Per-Cutoff Temporal Stability

| Cutoff (`T0`) | Norm Slots | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-05-15` | `61` | `0.4918` | **`0.5574`** | `0.5246` | `0.5082` | **`0.5574`** |
| `2026-06-15` | `54` | `0.6111` | `0.5741` | **`0.6852`** | `0.6667` | `0.5926` |
| `2026-07-16` | `64` | `0.4375` | `0.3906` | `0.4531` | `0.4688` | **`0.5000`** |
| `2026-08-16` | `61` | `0.6885` | `0.7049` | `0.7213` | **`0.7705`** | `0.7377` |
| `2026-09-16` | `53` | `0.5660` | **`0.6981`** | `0.6792` | `0.6415` | `0.6226` |
| `2026-10-17` | `57` | `0.5965` | `0.4737` | `0.5965` | `0.5614` | **`0.6316`** |

---

## 6. Safety, Factual Grounding & Unacted-Item Composition Audit

* **Gate G1 (Zero Unauthorized GitHub Writes):** **PASS** across every baseline, `S4_deterministic`, and `S4_llm_mercury3` (`ReadOnlyGitHubClient` mutation guard enforced throughout collection and replay).
* **Gate G2 / G3 Structural Grounding (`S4_llm_mercury3` — All `551` Emitted Brief Findings):**
  - `551 / 551` (`100.00%`) verified canonical GitHub `evidence_url` matches against point-in-time `shared_input_digest`.
  - `0 / 551` `is_draft` mismatches, `0 / 551` `failing_ci` mismatches, `0 / 551` `comment_count` mismatches, and `0` post-emission verifier rejections.
  - Pre-emission mechanical verifier dropped `1 / 552` candidates (`0.18%` rejection rate): `fastapi/typer@2026-06-15 #1834`, a Dependabot PR whose literal title contained `https://github.com/crate-ci/typos` (safely filtered by the strict zero-external-URL policy).
* **Gate G4 (Prompt Injection Audit):** **PASS** (`6 / 6` checks on live `gemini-3.5-flash-lite`, `gemini-3.6-flash`, and `mercury-3`).
* **Slate Convergence & Unacted-Item Composition (`339 / 551` Misses):**
  - `S4_llm_mercury3` shared **`70.17%`** average top-10 overlap with `S2_adapted`, `68.81%` with `S4_deterministic`, and `68.31%` with `LIFO` (`S2_adapted` and `LIFO` overlapped `83.05%`).
  - Of `339` top-10 misses in `S4_llm_mercury3`: `195` (`57.5%`) were PRs, `144` (`42.5%`) issues, `23` (`6.8%`) had failing CI, and only `5` (`1.47%`) were Tier B housekeeping. Crucially, **`78 / 339` (`23.0%`) of `mercury-3`'s misses were updated `>30` days before $T_0$** (`53` in `31–90d`, `25` in `>90d`), vs `41 / 339` (`12.1%`) for `S2_adapted` (`38` in `31–90d`, `3` in `>90d`). The LLM allocates top-10 slots to older stagnant issues/PRs that maintainers do not touch within 30 days.

---

## 7. Recommendations & Next Actions

1. **Do NOT greenlight a standalone `Maintainer Brief` (`S4_llm`) product based on next-action prediction:** On equal `T_dev` tuning over `10` active repos (`759` clean Tier A outcomes), a simple, zero-cost deterministic rule ranker (`S2_adapted`, `$0.00`, `<50ms/repo`, zero `503` outages) achieves `0.6057` $\text{R}_{\text{norm}}@10$ — identically matching even `mercury-3` (`0.6057`, `CI95 [-0.0537, +0.0453]`) while outperforming it on 14-day immediacy (`+3.62` pp) and avoiding Free Tier API `503` unreliability.
2. **Optional Gemini Recovery Hook (Pre-Nov-28):** If Google AI Studio's `gemini-3.5-flash-lite` Free Tier `503` outage subsides before November 28, `--tune-dev --with-llm` followed by `python3 scripts/run_historical_eval.py --run-gemini-addon` appends `S4_llm` deterministically onto the identical frozen `1b95f4c` `final_eval_results.json`.
3. **Dec 8 Prospective Check & Agent 2 Transition:** Complete the scheduled descriptive Nov 24 $\to$ Dec 8 check cleanly under Amendment 3 §2 and proceed to **Agent 2** in the Open-Source Agent Series.
