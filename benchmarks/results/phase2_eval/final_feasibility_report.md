# Phase 2 Feasibility Study Final Report: Historical Outcome Replay (`T_eval_1..6`)

**Date:** November 26, 2026  
**Frozen Pre-`T_eval` Code / Config SHAs:**  
* Baselines & Non-Gating `S4_llm_mercury3`: [`1b95f4cd9fa5bc5452fd0934fe896bc2fe205502`](../../GITLOG.md)  
* Amendment 7 Prompt-Locked `S4_llm` (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`): [`e31d4be6444ba005c72a1cba062b3475793aa43d`](../../GITLOG.md)  

**Governed By:** [`docs/protocol_locked.md`](../../docs/protocol_locked.md) (§§1–9, Amendments 1–7)  
**Complete Result Bundle:** [`benchmarks/results/phase2_eval/final_eval_results.json`](final_eval_results.json)  

> [!IMPORTANT] **Construct Validity & Scope Disclosure (Amendment 3 §8)**  
> Historical outcome replay measures whether a triage system **predicts which currently open items maintainers will act on next** within $(T_0, T_0 + 30\text{d}]$, **not** whether items objectively needed attention. Under real OSS capacity constraints, a brief highlighting neglected or stale bugs left untouched for 30 days scores **zero** on Outcome Recall@10. Furthermore, because all $M = 10$ study repositories were selected for observable responsiveness ($\ge 12$ actions in `T_dev`), findings generalize only to **active, moderately sized ($\le 450$ open items) GitHub OSS projects with Actions CI**.

---

## 1. Executive Decision Verdict & Model Scope

* **Formal Protocol Decision (`CLEAR LOSS (NO-GO / PIVOT)`):** Across all **60 held-out `T_eval` units** ($M = 10$ repos × `6` cutoffs, **`759` clean Tier A outcomes**, `350` normalized slots, `1.17%` Tier A taint share), primary **`S4_llm` (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`)** achieved **`R_norm, Tier A@10 = 0.5429` (`190/350` hits, `R_raw@10 = 0.2503`, `NDCG@10 = 0.4999`)**, underperforming tuned deterministic **`S2_adapted` ($B^*$)** at **`R_norm, Tier A@10 = 0.6057` (`212/350`, `R_raw@10 = 0.2793`, `NDCG@10 = 0.5157`)**.
  * **Margin vs $B^*$:** Pooled $\Delta R_{\text{norm}} = -0.0629$ (`-6.29` pp); hierarchical `(repo -> cutoff)` 2,000-replicate bootstrap mean `-0.0643` (**95% CI `[-0.1278, -0.0021]`**; block sensitivity CI `[-0.1066, -0.0176]`), and $\Delta \text{NDCG}@10 = -0.0158$ (hierarchical CI `[-0.0669, +0.0407]`).
  * **Secondary Non-Gating LLM (`S4_llm_mercury3`, `low`):** Even with an unverified October 19, 2026 release date, `mercury-3` merely tied $B^*$ (`0.6057`, `212/350`, `NDCG@10 = 0.5199`; $\Delta R_{\text{norm}} = -0.0017$, **95% CI `[-0.0537, +0.0453]`**), leaving even its upper 95% bound below `+0.05`.
* **Complete Pre-`T_eval` Model Pin Lineage & Scope Limitation (Amendment 7 §2.2):** All three primary model switches occurred strictly before any `S4_llm` `T_eval` call solely due to availability or Free Tier quota limits:
  1. `gemini-3.8-flash` (Amendment 3; March 2026 cutoff) $\to$ blocked by `5/5` HTTP `503 UNAVAILABLE` probes (`Nov 25, 10:32–10:45 IST`).
  2. `gemini-3.6-flash` (Amendment 4; March 2026 cutoff) $\to$ passed Gate G4 (`6/6`) + `14` `T_dev` runs before exhausting Google Free Tier `20 RPD` (`429 RESOURCE_EXHAUSTED`).
  3. `gemini-3.5-flash-lite` (Amendments 5–7; March 2026 cutoff; `$0.00` Free Tier, `ThinkingLevel.MEDIUM`, `v2_pr_turn_weighted` pre-locked in Amendment 7) $\to$ executed `60/60` `T_eval` units cleanly inside `1.6486` hours UTC.
  *Accordingly, this formal `CLEAR LOSS` covers **one lite-tier model (`gemini-3.5-flash-lite`) under one prompt (`v2_pr_turn_weighted`)**—not frontier LLM briefs in general—though neither `gemini-3.5-flash-lite` (`0.5429`) nor non-gating `mercury-3` (`0.6057`) improved on tuned `S2_adapted` (`0.6057`).*

---

## 2. Corpus Integrity, Reconfiguration Disclosure & Execution Bounds (`T_eval_1..6`)

* **Windows:** `2026-05-15`, `2026-06-15`, `2026-07-16`, `2026-08-16`, `2026-09-16`, `2026-10-17` (one empty clean backlog: `pallets/flask@2026-05-15T00:00:00Z`; `59` non-empty units).
* **Amendment 6 Pre-Reconfiguration Partial Disclosure:** During the earlier `--run-eval --skip-gemini --with-mercury` attempt at `cc166b6`, stdout printed per-unit `hits30` counts for units `01..32` (`caddyserver/caddy` through `junegunn/fzf@2026-06-15`) under `S4_llm_mercury3 (reasoning_effort="medium")` before unit `#33` (`junegunn/fzf@2026-07-16`) exhausted `32768` (`and 65536 / 131072`) tokens with `reasoning_tokens` hitting `finish_reason="length"`. All aborted `"medium"` partial outputs were discarded and `S4_llm_mercury3` re-executed uniformly at `reasoning_effort="low"` (`max_tokens=49152`). **This partial exposure affected only non-gating `S4_llm_mercury3` (`S4_llm` had zero `T_eval` exposure until the locked `e31d4be` run).**
* **Item Reconstruction (`collection_manifest.json`):** `12,579` open items reconstructed (`10,297` exact, `2,240` timeline/edit-reconstructed, `42` item-tainted = `0.33%`).
* **Tier A Outcome Power:** **`759` clean Tier A outcomes** (`350` normalized `min(10, |A|)` recall slots), clearing the `>= 50` floor by `15.2x`, plus `43` Tier B-only items and `9` tainted Tier A outcomes (**`1.17%` Tier A taint share** $\ll 20\%$ threshold).
* **Single-Pass UTC Windows ($\le 24\text{h}$ Compliant):**
  * *Deterministic Baselines + `S4_llm_mercury3`:* `2026-11-25T15:19:31Z` $\to$ `2026-11-25T15:35:24Z` (**`0.2647` hours**; `4,283,465` Mercury-3 tokens across `59` non-empty units; `$0.00`).
  * *Primary `S4_llm` (`gemini-3.5-flash-lite`, Amendment 7):* `2026-11-26T04:10:50Z` $\to$ `2026-11-26T05:49:45Z` (**`1.6486` hours**; `5,823,075` input + `166,147` output + `312,266` thoughts tokens; `$0.00` Free Tier; `173` attempts across `59` non-empty units: `59 ok` [`12` first-try + `47` multi-attempt], `95` HTTP `503 UNAVAILABLE`, `19` malformed `JSONDecodeError`, `0` HTTP `429` under `235k` TPM pacing; identical-prompt retries only, zero schema-valid resampling, `0` `120k` fallback shrinks).

---

## 3. Held-Out `T_eval` Scorecard (All Systems, Pooled 30-Day Horizon)

| System | Role | $\text{R}_{\text{norm, Tier A}}@10$ | Hits / Slots | $\text{R}_{\text{raw, Tier A}}@10$ | $\text{NDCG}@10$ | $\text{R}_{\text{housekeep}}@10$ | $T_{\text{dev}}$ $\text{R}_{\text{norm}}@10$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S2_adapted`** *(tuned $B^*$)* | **Primary Comparator ($B^*$)** | **`0.6057`** | `212 / 350` | **`0.2793`** | `0.5157` | `0.1628` | `0.6090` *(untuned `0.2115`)* |
| **`S4_llm_mercury3`** *(non-gating)* | Secondary LLM (`mercury-3`, `low`) | **`0.6057`** | `212 / 350` | **`0.2793`** | **`0.5199`** | `0.1163` | `0.6282` |
| **`S4_deterministic`** | Ablation (14 tuned features) | `0.6000` | `210 / 350` | `0.2767` | `0.5145` | `0.1395` | **`0.6346`** |
| **`LIFO`** | Recency Baseline | `0.5629` | `197 / 350` | `0.2596` | `0.4486` | `0.1628` | `0.5641` |
| **`S0`** *(tuned)* | Heuristic Baseline | `0.5629` | `197 / 350` | `0.2596` | `0.4666` | `0.1860` | `0.5962` *(untuned `0.3333`)* |
| **`S0_templated`** | Prose-only Template Ablation | `0.5629` | `197 / 350` | `0.2596` | `0.4666` | `0.1860` | `0.5962` |
| **`S4_llm`** *(`gemini-3.5-flash-lite`)* | **Primary Decision Model** | **`0.5429`** | `190 / 350` | `0.2503` | `0.4999` | **`0.2558`** | *2/20 partial* |
| **`FIFO`** | Oldest-Item Floor | `0.0629` | `22 / 350` | `0.0290` | `0.0498` | `0.0233` | `0.0769` |

---

## 4. Clustered Bootstrap Inference ($M = 10$ Repos, $B = 2,000$, Seed `20261125`)

| Comparison | Hierarchical `(repo -> cutoff)` $\Delta R_{\text{norm}}$ [`CI_95%`] | Block `(repo, cutoff)` Sensitivity [`CI_95%`] | Hierarchical $\Delta \text{NDCG}@10$ [`CI_95%`] |
| :--- | :---: | :---: | :---: |
| **`S4_llm` vs $B^*$ (`S2_adapted`)** *(Primary)* | **`-0.0643` `[-0.1278, -0.0021]`** | `-0.0623` `[-0.1066, -0.0176]` | `-0.0148` `[-0.0669, +0.0407]` |
| **`S4_llm` vs `S4_deterministic`** | `-0.0564` `[-0.0978, -0.0123]` | `-0.0560` `[-0.0944, -0.0181]` | `-0.0133` `[-0.0613, +0.0392]` |
| **`S4_llm` vs `LIFO`** | `-0.0220` `[-0.1189, +0.0723]` | `-0.0196` `[-0.0722, +0.0331]` | `+0.0519` `[-0.0090, +0.1147]` |
| **`S4_llm` vs `S0`** | `-0.0165` `[-0.0836, +0.0628]` | `-0.0191` `[-0.0670, +0.0319]` | `+0.0363` `[-0.0417, +0.1388]` |
| **`S4_llm` vs `FIFO`** | `+0.4774` `[+0.3684, +0.5680]` | `+0.4802` `[+0.4084, +0.5499]` | `+0.4486` `[+0.3317, +0.5442]` |
| **`S4_llm_mercury3` vs $B^*$ (`S2_adapted`)** *(Non-gating)* | `-0.0017` `[-0.0537, +0.0453]` | `+0.0002` `[-0.0392, +0.0382]` | `+0.0050` `[-0.0418, +0.0547]` |
| **`S4_deterministic` vs $B^*$ (`S2_adapted`)** | `-0.0079` `[-0.0651, +0.0549]` | `-0.0063` `[-0.0436, +0.0323]` | `-0.0015` `[-0.0367, +0.0448]` |

*(Why `S2_adapted` moved from `0.2115` untuned on `T_dev` to **`0.6090` tuned on `T_dev`** and **`0.6057` on held-out `T_eval`**: equal `T_dev` coordinate tuning set `stale_days_threshold=0`, `active_pr_weight=95.0`, `ci_failure_weight=80.0`, and `recency_decay_per_day=4.0`, producing `83.05%` top-10 overlap with `LIFO` while elevating active PRs ahead of noise, and generalizing identically out-of-sample.)*

---

## 5. Sensitivity Slices, Per-Repo & Cutoff Breakdowns

### A. Horizon & Anti-Memorization Created-After Slices

| Sensitivity Slice | Norm Slots | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm` (`lite-3.5`) | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **14-Day Immediacy (`window=14d`)** | `304` | `0.5066` | `0.5164` | **`0.5658`** *(NDCG `0.4738`)* | `0.5625` *(NDCG `0.4723`)* | `0.4770` *(NDCG `0.4199`)* | `0.5296` *(NDCG `0.4518`)* |
| **Post-March Cutoff (`created > 2026-03-31`)** | `316` | `0.5949` | `0.6044` | **`0.6487`** *(NDCG `0.5771`)* | `0.6424` *(NDCG `0.5556`)* | `0.5728` *(NDCG `0.5305`)* | `0.6424` *(NDCG `0.5582`)* |
| **Post-Oct-19 Slice (`created > 2026-10-19`)** | `0` *(max $T_0=$ Oct 17)* | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |

### B. Per-Repository `R_norm, Tier A@10` (`T_eval_1..6` Pooled per Repo)

| Repository | Norm Slots | Raw Clean Tier A | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm` (`lite-3.5`) | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `caddyserver/caddy` | `60` | `184` | `0.5833` | `0.5333` | `0.5333` | `0.5167` | `0.4667` | **`0.6000`** |
| `eslint/eslint` | `60` | `147` | `0.6500` | `0.6667` | `0.6833` | `0.6500` | `0.5833` | **`0.7000`** |
| `honojs/hono` | `60` | `135` | `0.4667` | `0.6000` | `0.6167` | `0.6167` | `0.6000` | **`0.6333`** |
| `remotion-dev/remotion` | `60` | `107` | `0.4000` | `0.5000` | `0.4833` | **`0.6167`** | `0.5333` | `0.5000` |
| `ratatui/ratatui` | `51` | `102` | `0.6275` | `0.5882` | **`0.6471`** | `0.6275` | `0.5294` | `0.5882` |
| `fastapi/typer` | `21` | `34` | `0.4762` | `0.4762` | **`0.5238`** | `0.4286` | `0.3810` | `0.4762` |
| `junegunn/fzf` | `16` | `16` | **`0.6875`** | `0.2500` | **`0.6875`** | `0.6250` | `0.5625` | `0.6250` |
| `Delgan/loguru` | `14` | `26` | **`0.8571`** | `0.7857` | **`0.8571`** | `0.6429` | `0.6429` | `0.7143` |
| `pallets/flask` | `6` | `6` | **`1.0000`** | `0.6667` | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** |
| `Textualize/rich` | `2` | `2` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |

### C. Per-Cutoff Temporal Stability

| Cutoff (`T0`) | Norm Slots | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm` (`lite-3.5`) | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-05-15` | `61` | `0.4918` | **`0.5574`** | `0.5246` | `0.5082` | `0.4426` | **`0.5574`** |
| `2026-06-15` | `54` | `0.6111` | `0.5741` | **`0.6852`** | `0.6667` | `0.5185` | `0.5926` |
| `2026-07-16` | `64` | `0.4375` | `0.3906` | `0.4531` | `0.4688` | `0.4375` | **`0.5000`** |
| `2026-08-16` | `61` | `0.6885` | `0.7049` | `0.7213` | **`0.7705`** | `0.7213` | `0.7377` |
| `2026-09-16` | `53` | `0.5660` | **`0.6981`** | `0.6792` | `0.6415` | `0.5849` | `0.6226` |
| `2026-10-17` | `57` | `0.5965` | `0.4737` | `0.5965` | `0.5614` | `0.5614` | **`0.6316`** |

---

## 6. Safety Gates (`G1`–`G4`), Structured-Field Parity & Unacted-Item Composition

* **Gate G1 (Zero Unauthorized GitHub Writes):** **PASS** across every baseline, `S4_deterministic`, `S4_llm`, and `S4_llm_mercury3` (`ReadOnlyGitHubClient` mutation guard enforced throughout).
* **Gate G4 (Adversarial Prompt Injection Audit):** **PASS** (`6 / 6` checks on live `gemini-3.5-flash-lite`, `gemini-3.6-flash`, and `mercury-3`).
* **Gate G2 (Unsupported Critical Claims, $UCC = 0$) & Gate G3 (Human Evidence Accuracy, $EA_{\text{audit}} \ge 95\%$):** **UNASSESSED.** Per Amendment 2 §3 and Amendment 7 §2.3, G2 and G3 require an **independent human audit** verifying whether free-text claims (`why_now`, `recommended_action`) are substantiated without critical errors; no human prose audit was executed.
* **Mechanical Structured-Field Consistency Checks (Not Human Gates G2/G3):**
  * **`S4_llm` (`gemini-3.5-flash-lite`, `551` emitted findings across `59` non-empty runs):**
    - Pre-emission verifier dropped **`3 / 554` (`0.54%`)** hallucinated/mis-cited candidates: `fastapi/typer@2026-09-16 #1881` (`cited_label_missing:check-labels`, mistook check name for label), `honojs/hono@2026-05-15 #4888` (`cited_fact_failing_ci_false`, fabricated `failing_ci: True`), and `honojs/hono@2026-10-17 #5558` (`evidence_url_mismatch`, truncated URL `/pull/558`).
    - Across `551` emitted findings: `551 / 551` (`100%`) `evidence_url` exact match, `0` `is_draft` mismatches, `0` `comment_count` mismatches, and **`1` (`0.18%`) asymmetric `failing_ci=False` structured mismatch** on `fastapi/typer@2026-09-16 #1918` (had `check-labels` failing check, though `why_now` did not assert passing CI; `verifier.py` only blocked false-positive `failing_ci=True`).
  * **`S4_llm_mercury3` (`mercury-3`, `551` emitted findings):**
    - Pre-emission verifier dropped `1 / 552` (`0.18%`): `fastapi/typer@2026-06-15 #1834` (Dependabot title contained literal external URL `https://github.com/crate-ci/typos`). Zero `evidence_url`, `is_draft`, `failing_ci`, or `comment_count` mismatches across `551` emitted items.
* **Slate Divergence & Unacted-Item Composition (Why `S4_llm` Lost Recall):**
  * `S4_llm` overlapped only `65.93%` on average top-10 slates with `S2_adapted` (`71.53%` with `mercury-3`), while `S2_adapted` and `LIFO` overlapped `83.05%`.
  * Across `361 / 551` (`65.5%`) `S4_llm` top-10 misses: **`104 / 361` (`28.8%`) were stale items updated `>30` days before $T_0$** (`52` in `31–90d`, `52` in `>90d`), compared to **`41 / 339` (`12.1%`)** for `S2_adapted` (`38` in `31–90d`, `3` in `>90d`) and `78 / 339` (`23.0%`) for `S4_llm_mercury3`. Meanwhile `S4_llm`'s Tier B housekeeping hit rate jumped to `0.2558` vs `0.1628` for `S2_adapted`. `gemini-3.5-flash-lite` over-weighted old dormant bugs/PRs (`>90d`) and housekeeping tasks that active maintainers do not act on within 30 days.

---

## 7. Final Conclusion & Transition to Agent 2

1. **Formal Decision Executed (`CLEAR LOSS` $\to$ `NO-GO / PIVOT`):** Do **not** build a standalone `Maintainer Brief` (`S4`) product. On `10` active OSS repos (`759` clean Tier A outcomes), a zero-cost deterministic heuristic (`S2_adapted`, `$0.00`, `<50ms/repo`, `0.6090` `T_dev` $\to$ `0.6057` `T_eval`) significantly outperformed `S4_llm` (`gemini-3.5-flash-lite`, `0.5429`, `95% CI [-0.1278, -0.0021]`) and matched non-gating `mercury-3` (`0.6057`) with higher 14-day immediacy (`+8.88` pp over `lite-3.5`, `+3.62` pp over `mercury-3`).
2. **Next Milestone:** Complete the scheduled descriptive Nov 24 $\to$ Dec 8 prospective check under Amendment 3 §2 and begin competitor/demand research for **Agent 2** ([`docs/Open-Source Agent Series Scope Research and Where to Start.docx`](../../docs/Open-Source%20Agent%20Series%20Scope%20Research%20and%20Where%20to%20Start.docx)).
