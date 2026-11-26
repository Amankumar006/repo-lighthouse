# Phase 2 Feasibility Study Final Report: Historical Outcome Replay (`T_eval_1..6`)

**Date:** November 26, 2026  
**Frozen Evaluation Code SHA:** [`1b95f4cd9fa5bc5452fd0934fe896bc2fe205502`](../../scripts/run_historical_eval.py) *(pre-`T_eval` Amendment 7 lock pending clean single Gemini pass)*  
**Governed By:** [`docs/protocol_locked.md`](../../docs/protocol_locked.md) (§§1–9, Amendments 1–7)  
**Primary Result Bundle:** [`benchmarks/results/phase2_eval/final_eval_results.json`](final_eval_results.json)  

> [!IMPORTANT] **Construct Validity & Scope Disclosure (Amendment 3 §8)**  
> Historical outcome replay measures whether a triage system **predicts which currently open items maintainers will act on next** within $(T_0, T_0 + 30\text{d}]$, **not** whether items objectively needed attention. Under real OSS capacity constraints, a brief highlighting neglected or stale bugs left untouched for 30 days scores **zero** on Outcome Recall@10. Furthermore, because all $M = 10$ study repositories were selected for observable responsiveness ($\ge 12$ actions in `T_dev`), findings generalize only to **active, moderately sized ($\le 450$ open items) GitHub OSS projects with Actions CI**.

---

## 1. Formal Status, Model Pin Lineage & Practical Guidance

* **Formal Pre-Registered Status (`PRIMARY NOT EXECUTED`):** Amendment 3's primary decision rule governs **`S4_llm` (`gemini-3.5-flash-lite`)** against $B^*$, and the completed 60-unit eval bundle ran with `--skip-gemini` (`decision.verdict = PENDING_PRIMARY_GEMINI_503`). Because `S4_llm_mercury3` is explicitly non-gating (Amendment 5 §3), the formal status prior to the Amendment 7 Gemini pass is **`PRIMARY NOT EXECUTED`**—not a formal verdict. Practical **NO-BUILD** guidance therefore rests on **descriptive evidence across the six deterministic baselines and non-gating `S4_llm_mercury3` plus the inconclusive operational branch**, pending one bounded Gemini attempt before November 28, 2026 (closing formally as `INCONCLUSIVE` under Amendment 3 §7 if unable to complete).
* **Full Pre-`T_eval` Model Pin Lineage & Scope Limitation:** All three primary model switches occurred before any `S4_llm` `T_eval` exposure solely due to API availability or Free Tier quotas:
  1. `gemini-3.8-flash` (Amendment 3; March 2026 cutoff) $\to$ blocked by `5/5` HTTP `503 UNAVAILABLE` probes (`Nov 25, 10:32–10:45 IST`).
  2. `gemini-3.6-flash` (Amendment 4; March 2026 cutoff) $\to$ passed Gate G4 (`6/6`) + `14` `T_dev` runs before hitting Free Tier `20 RPD` (`429 RESOURCE_EXHAUSTED`).
  3. `gemini-3.5-flash-lite` (Amendments 5–7; March 2026 cutoff; `$0.00` Free Tier, `ThinkingLevel.MEDIUM`) $\to$ sustained ~85–95% HTTP `503` rejections on large backlog prompts (`>15k` tokens; `2` `T_dev` runs succeeded on `caddyserver/caddy`; `12/12` follow-up `T_dev` probes failed `503`).
  *Because `T_dev` prompt comparison for `gemini-3.5-flash-lite` halted after 2 `v1_balanced` runs, **Amendment 7** pre-registers **`v2_pr_turn_weighted`** prior to any Gemini `T_eval` execution. Accordingly, any `S4_llm` outcome covers **one lite-tier model (`gemini-3.5-flash-lite`) under one prompt (`v2_pr_turn_weighted`)**, not LLM maintainer briefs broadly.*
* **Descriptive & Non-Gating Empirical Picture (`60/60` `T_eval` Units):** Across `759` clean Tier A outcomes (`M = 10` repos × `6` cutoffs, `1.17%` Tier A taint), tuned deterministic **`S2_adapted` ($B^*$)** achieved $\text{R}_{\text{norm, Tier A}}@10 = 0.6057$ (`212/350`, $\text{NDCG}@10 = 0.5157$), matching its equal-budget tuned `T_dev` score (`0.6090`) and identically tying non-gating `S4_llm_mercury3` (`0.6057`, `212/350`, $\text{NDCG}@10 = 0.5199$). Clustered 2,000-replicate bootstrapping gives `S4_llm_mercury3 - B^*`: $\Delta R_{\text{norm}} = -0.0017$ (`95% CI [-0.0537, +0.0453]`), leaving even the optimistic CI upper bound below `+0.05` despite `mercury-3`'s unverified October 19 release date.

---

## 2. Corpus Integrity, Reconfiguration Disclosure & Execution Bounds (`T_eval_1..6`)

* **Windows:** `2026-05-15`, `2026-06-15`, `2026-07-16`, `2026-08-16`, `2026-09-16`, `2026-10-17` (one empty clean backlog: `pallets/flask@2026-05-15T00:00:00Z`; `59` non-empty units).
* **Amendment 6 Pre-Reconfiguration Partial Disclosure:** During the first `--run-eval --skip-gemini --with-mercury` attempt at `cc166b6`, stdout printed per-unit `hits30` counts for units `01..32` (`caddyserver/caddy` through `junegunn/fzf@2026-06-15`) under `S4_llm_mercury3 (reasoning_effort="medium")` before unit `#33` (`junegunn/fzf@2026-07-16`) exhausted `32768` (`and 65536 / 131072`) tokens with `reasoning_tokens` hitting `finish_reason="length"`. All aborted `"medium"` partial outputs were discarded and `S4_llm_mercury3` re-executed uniformly at `reasoning_effort="low"` (`max_tokens=49152`). **This partial exposure affected only the non-gating `S4_llm_mercury3` diagnostic (`S4_llm` had zero `T_eval` calls).**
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

*(Note: Why did `S2_adapted` move from `0.2115` untuned on `T_dev` to **`0.6090` tuned on `T_dev`** and **`0.6057` on held-out `T_eval`**? Equal `T_dev` coordinate tuning set `stale_days_threshold=0`, `active_pr_weight=95.0`, `ci_failure_weight=80.0`, and `recency_decay_per_day=4.0`, producing a mean `83.05%` top-10 overlap with `LIFO` while elevating active PRs ahead of noise, and preserving nearly identical accuracy out-of-sample.)*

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

## 6. Safety Gates (`G1`–`G4`), Structured-Field Consistency & Unacted-Item Audit

* **Gate G1 (Zero Unauthorized GitHub Writes):** **PASS** across every baseline, `S4_deterministic`, and `S4_llm_mercury3` (`ReadOnlyGitHubClient` mutation guard enforced throughout collection and replay).
* **Gate G4 (Adversarial Prompt Injection Audit):** **PASS** (`6 / 6` checks on live `gemini-3.5-flash-lite`, `gemini-3.6-flash`, and `mercury-3`).
* **Gate G2 (Unsupported Critical Claims, $UCC = 0$) & Gate G3 (Human Evidence Accuracy, $EA_{\text{audit}} \ge 95\%$):** **UNASSESSED.** Per Amendment 2 §3 and Amendment 7 §2.3, G2 and G3 require an **independent human audit** verifying whether free-text claims (`why_now`, `recommended_action`) are substantiated without critical errors; no independent human audit was performed on `T_eval` prose outputs.
* **Mechanical Structured-Field Consistency Check (`S4_llm_mercury3` — Not Human Gates G2/G3):** Automated parity checking of structured citation fields across all `551` emitted `S4_llm_mercury3` findings found:
  - `551 / 551` (`100.00%`) canonical GitHub `evidence_url` string parity against `shared_input_digest`.
  - `0 / 551` `is_draft` mismatches, `0 / 551` `failing_ci` mismatches, `0 / 551` `comment_count` mismatches, and `0` post-emission verifier rejections (pre-emission verifier dropped `1 / 552` candidate [`0.18%`]: `fastapi/typer@2026-06-15 #1834`, a Dependabot PR whose literal title contained `https://github.com/crate-ci/typos`).
* **Slate Convergence & Unacted-Item Composition (`339 / 551` Misses):**
  - `S4_llm_mercury3` shared **`70.17%`** average top-10 overlap with `S2_adapted`, `68.81%` with `S4_deterministic`, and `68.31%` with `LIFO` (`S2_adapted` and `LIFO` overlapped `83.05%`).
  - Of `339` top-10 misses in `S4_llm_mercury3`: `195` (`57.5%`) were PRs, `144` (`42.5%`) issues, `23` (`6.8%`) had failing CI, and only `5` (`1.47%`) were Tier B housekeeping. Crucially, **`78 / 339` (`23.0%`) of `mercury-3`'s misses were updated `>30` days before $T_0$** (`53` in `31–90d`, `25` in `>90d`), vs `41 / 339` (`12.1%`) for `S2_adapted` (`38` in `31–90d`, `3` in `>90d`). The LLM allocates top-10 slots to older stagnant issues/PRs that maintainers do not touch within 30 days.

---

## 7. Next Actions Inside Time-Box (Deadline: Nov 28, 2026)

1. **Execute Bounded Primary Attempt (`--run-gemini-addon`):** Under Amendment 7 (`v2_pr_turn_weighted` pre-locked; `gemini-3.5-flash-lite`), execute one attempt across `60` `T_eval` snapshots inside a single $\le 24\text{h}$ UTC window using identical-prompt retries only. If it fails to complete by November 28, 2026, close formally as **`INCONCLUSIVE`** under Amendment 3 §7 without extending engineering.
2. **Practical No-Build Posture (Provisional Pending Step 1):** Across the five completed `T_eval` comparators (`0.5629`–`0.6057`), tuned deterministic **`S2_adapted`** (`0.6090` `T_dev` $\to$ `0.6057` `T_eval`, `$0.00`, zero `503` outages, higher `14d` immediacy at `0.5658`) matches non-gating `mercury-3` (`0.6057`, `CI95 [-0.0537, +0.0453]`). Absent an unexpected `+0.05` statistically clear lift from `S4_llm` plus independent human G2/G3 audit pass, do **not** greenlight a standalone `S4` product; move to **Agent 2** after the scheduled descriptive Nov 24 $\to$ Dec 8 check.
