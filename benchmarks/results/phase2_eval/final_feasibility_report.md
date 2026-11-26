# Phase 2 Feasibility Study Final Report: Historical Outcome Replay (`T_eval_1..6`)

**Date:** November 26, 2026  
**Frozen Evaluation & Audit SHAs:**  
* Baselines & Non-Gating `S4_llm_mercury3`: [`1b95f4cd9fa5bc5452fd0934fe896bc2fe205502`](../../GITLOG.md)  
* Amendment 7 Prompt-Locked `S4_llm` (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`): [`e31d4be6444ba005c72a1cba062b3475793aa43d`](../../GITLOG.md)  
* Raw `60/60` Execution State Tag Target: `e5d693bf9854d0d7cf2af4fa694ba03e0b99715e` (`phase2-eval-raw`)  

**Governed By:** [`docs/protocol_locked.md`](../../docs/protocol_locked.md) (§§1–9, Amendments 1–7)  
**Complete Result Bundle:** [`benchmarks/results/phase2_eval/final_eval_results.json`](final_eval_results.json)  

> [!IMPORTANT] **Construct Validity & Scope Mandate (Amendment 3 §8)**  
> Historical outcome replay measures whether a system **predicts which currently open items maintainers will act on next** within $(T_0, T_0 + 30\text{d}]$, **NOT** whether items objectively needed maintenance or whether a brief is useful in practice. A brief surfacing genuinely important neglected or stale bugs left untouched for 30 days scores **zero** on Outcome Recall@10 (as reflected in `S4_llm`'s `28.8%` miss share on `>30`-day stagnant items vs `12.1%` for `S2_adapted`). Results must **not** be read as proving or disproving normative bug importance, and apply strictly to **active, moderately sized ($\le 450$ open items) GitHub OSS projects with Actions CI**.

---

## 1. Executive Decision Verdict & Model Spread

* **Primary Result — Below Plain Recency & Tuned Baselines:** On held-out `T_eval_1..6` ($M = 10$ repos × `6` cutoffs, **`759` clean Tier A outcomes**, `350` normalized `min(10, |A|)` slots, `1.17%` Tier A taint share), primary **`S4_llm` (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`)** achieved **`R_norm, Tier A@10 = 0.5429` (`190/350` hits, `R_raw@10 = 0.2503` [`190/759`], `NDCG@10 = 0.4999`)**—scoring **below plain recency (`LIFO = 0.5629`, `197/350`)** as well as tuned **`S2_adapted` ($B^* = 0.6057$, `212/350`, `NDCG@10 = 0.5157`)** and **`S4_deterministic` (`0.6000`, `210/350`)**.
* **Formal Protocol Decision (`CLEAR LOSS (NO-GO / PIVOT)`):** Under Amendment 3 §5, any $\Delta R_{\text{norm}} < 0.00$ against $B^*$ is a formal **CLEAR LOSS (`NO-GO / PIVOT`)** regardless of confidence-interval width. `S4_llm` underperformed the best baseline `S2_adapted` by **$\Delta R_{\text{norm}} = -0.0629$** (`-6.29` pp pooled) and $\Delta \text{NDCG}@10 = -0.0158$. Under 2,000-replicate clustered bootstrapping, the **hierarchical `(repo -> cutoff)` 95% CI is `[-0.1278, -0.0021]`** (upper end nearly touching zero; mean `-0.0643`), while the **`(repo, cutoff)` block-bootstrap 95% CI is `[-0.1066, -0.0176]`** (more clearly negative; mean `-0.0623`).
* **Model Spread & Generalizability Boundary (Amendment 7 §2.2):** Under the exact same `v2_pr_turn_weighted` prompt, secondary non-gating **`S4_llm_mercury3` (`mercury-3`, `low`, Oct 19 release)** scored **`0.6057`** (`212/350`, `NDCG@10 = 0.5199`, $\Delta R_{\text{norm}} = -0.0017$, `95% CI [-0.0537, +0.0453]`)—a **6.29-point spread** above `gemini-3.5-flash-lite` (`0.5429`). Combined with the pre-`T_eval` pin transitions (`gemini-3.8-flash` $\to$ `gemini-3.6-flash` $\to$ `gemini-3.5-flash-lite`, all for availability/quota reasons) and single-prompt lock (`Amendment 7`), this result says **nothing about LLM briefs in general**. What the evidence establishes accurately is that **neither LLM tested beat the best simple deterministic baseline (`S2_adapted`), and the stronger model only tied it**.
* **Safety & Grounding Gates:** **G1** (`0` writes) and **G4** (`6/6` injection fixtures) **PASS**. **G2** (`UCC`) and **G3** (`EA_audit`) remain **UNASSESSED** (no independent human prose audit was run), though the **`CLEAR LOSS`** verdict does not depend on them.

---

## 2. Corpus Integrity, Pre-Reconfiguration Disclosure & Retry-Distribution Audit

* **Evaluation Schedule:** `2026-05-15`, `2026-06-15`, `2026-07-16`, `2026-08-16`, `2026-09-16`, `2026-10-17` (`pallets/flask@2026-05-15T00:00:00Z` had `0` clean open items; `59` non-empty units).
* **Amendment 6 Pre-Reconfiguration Partial Disclosure:** During an earlier `--run-eval --skip-gemini --with-mercury` run at `cc166b6`, stdout printed per-unit `hits30` counts for units `01..32` (`caddyserver/caddy` through `junegunn/fzf@2026-06-15`) under `S4_llm_mercury3 (reasoning_effort="medium")` before unit `#33` (`junegunn/fzf@2026-07-16`) exhausted `32768` (`and 65536 / 131072`) tokens with `reasoning_tokens` hitting `finish_reason="length"`. All aborted `"medium"` partial outputs were discarded and `S4_llm_mercury3` re-executed uniformly at `reasoning_effort="low"` (`max_tokens=49152`). **This affected only non-gating `S4_llm_mercury3` (`S4_llm` had zero `T_eval` calls until the locked Amendment 7 run at `e31d4be`).**
* **Item & Outcome Integrity (`collection_manifest.json`):** `12,579` open items reconstructed (`10,297` exact, `2,240` timeline/edit-reconstructed, `42` item-tainted = `0.33%`), yielding **`759` clean Tier A outcomes** (`350` normalized `min(10, |A|)` slots, `>= 50` floor cleared `15.2x`), `43` Tier B-only items, and `9` tainted Tier A outcomes (**`1.17%` Tier A taint share** $\ll 20\%$ limit).
* **Single-Pass UTC Windows ($\le 24\text{h}$ Compliant):**
  * *Deterministic Baselines + `S4_llm_mercury3`:* `2026-11-25T15:19:31Z` $\to$ `2026-11-25T15:35:24Z` (**`0.2647` hours**; `4,283,465` Mercury-3 tokens across `59` non-empty calls; `$0.00`).
  * *Primary `S4_llm` (`gemini-3.5-flash-lite`, Amendment 7):* `2026-11-26T04:10:50Z` $\to$ `2026-11-26T05:49:45Z` (**`1.6486` hours**; `5,823,075` input + `166,147` output + `312,266` thoughts tokens; `$0.00` Free Tier; `0` fallback shrinks; `0` HTTP `429`s).
* **Retry Distribution Audit Across `59` Non-Empty `S4_llm` Units (`173` Total API Calls):**
  * **HTTP `503 UNAVAILABLE` transport retries (`95` total):** `0` on `29` units, `1` on `11`, `2` on `6`, `3` on `2`, `4` on `5`, `5` on `2`, `7` on `1`, `8` on `1`, `9` on `1`, `12` on `1` unit.
  * **Malformed `JSONDecodeError` retries (`19` total):** **`0` on `48` units (`81.4%`), `1` on `5` units (`8.5%`), `2` on `5` units (`8.5%`), and `4` on `1` unit (`1.7%`: `junegunn/fzf @ 2026-08-16`)**—for `58 / 59` (`98.3%`) units, JSON retries stayed within Amendment 3's $\le 3$-retry cap. **Protocol Deviation Notice:** `junegunn/fzf @ 2026-08-16` used `4` consecutive unterminated-string/missing-quote `JSONDecodeError` retries (`0` `503`s) because Amendment 6 raised `max_retries=15` uniformly without separating JSON-parse retries from transport retries. This single unit is reported as a deviation from Amendment 3's 3-retry cap for unparseable output; its aggregate effect is unchanged (`attempt 5` scored **`0 / 1` hits [`hits_a = 0, ndcg_10 = 0.0`]**, identical to counting the unit as a strict-cap failure, so `190/350` stands).
  * **Total attempts per non-empty unit:** `{1: 26, 2: 10, 3: 6, 4: 5, 5: 5, 6: 2, 8: 1, 9: 1, 10: 2, 15: 1}` (`26` first-try successes; `33` units required $\ge 2$ attempts; `eval_retries = 47` records all post-attempt-1 HTTP `200` responses spanning `19` malformed JSONs + `28` passing retries).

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
| **`S4_llm` vs $B^*$ (`S2_adapted`)** *(Primary)* | **`-0.0643` `[-0.1278, -0.0021]`** | **`-0.0623` `[-0.1066, -0.0176]`** | `-0.0148` `[-0.0669, +0.0407]` |
| **`S4_llm` vs `S4_deterministic`** | `-0.0564` `[-0.0978, -0.0123]` | `-0.0560` `[-0.0944, -0.0181]` | `-0.0133` `[-0.0613, +0.0392]` |
| **`S4_llm` vs `LIFO`** | `-0.0220` `[-0.1189, +0.0723]` | `-0.0196` `[-0.0722, +0.0331]` | `+0.0519` `[-0.0090, +0.1147]` |
| **`S4_llm` vs `S0`** | `-0.0165` `[-0.0836, +0.0628]` | `-0.0191` `[-0.0670, +0.0319]` | `+0.0363` `[-0.0417, +0.1388]` |
| **`S4_llm` vs `FIFO`** | `+0.4774` `[+0.3684, +0.5680]` | `+0.4802` `[+0.4084, +0.5499]` | `+0.4486` `[+0.3317, +0.5442]` |
| **`S4_llm_mercury3` vs $B^*$ (`S2_adapted`)** *(Non-gating)* | `-0.0017` `[-0.0537, +0.0453]` | `+0.0002` `[-0.0392, +0.0382]` | `+0.0050` `[-0.0418, +0.0547]` |
| **`S4_deterministic` vs $B^*$ (`S2_adapted`)** | `-0.0079` `[-0.0651, +0.0549]` | `-0.0063` `[-0.0436, +0.0323]` | `-0.0015` `[-0.0367, +0.0448]` |

*(Why `S2_adapted` scored `0.6090` on `T_dev` and `0.6057` on `T_eval`: equal `T_dev` tuning updated `stale_days_threshold=0`, `active_pr_weight=95.0`, `ci_failure_weight=80.0`, and `recency_decay_per_day=4.0` from its `0.2115` untuned `T_dev` baseline, giving `83.05%` top-10 overlap with `LIFO` while promoting active PRs ahead of noise.)*

---

## 5. Sensitivity Slices, Per-Repository (Separating Low-Backlog `flask`) & Cutoff Breakdowns

### A. Horizon & Anti-Memorization Created-After Slices

| Sensitivity Slice | Norm Slots | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm` (`lite-3.5`) | `S4_llm_mercury3` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **14-Day Immediacy (`window=14d`)** | `304` | `0.5066` | `0.5164` | **`0.5658`** *(NDCG `0.4738`)* | `0.5625` *(NDCG `0.4723`)* | `0.4770` *(NDCG `0.4199`)* | `0.5296` *(NDCG `0.4518`)* |
| **Post-March Cutoff (`created > 2026-03-31`)** | `316` | `0.5949` | `0.6044` | **`0.6487`** *(NDCG `0.5771`)* | `0.6424` *(NDCG `0.5556`)* | `0.5728` *(NDCG `0.5305`)* | `0.6424` *(NDCG `0.5582`)* |
| **Post-Oct-19 Slice (`created > 2026-10-19`)** | `0` *(max $T_0=$ Oct 17)* | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |

### B. Per-Repository `R_norm, Tier A@10` (`pallets/flask` Control Reported Separately)

#### 9 Active Queues (`T_eval_1..6` Pooled Excluding `flask`)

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
| `Textualize/rich` | `2` | `2` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` |
| **Subtotal (9 Active Repos)** | **`344`** | **`753`** | `0.5552` (`191`) | `0.5610` (`193`) | **`0.5988`** (`206`) | `0.5930` (`204`) | `0.5349` (`184`) | **`0.5988`** (`206`) |

#### Low-Backlog Control (`pallets/flask`)

| Control Repo | Clean Open Queue Across `T_eval_1..6` | Norm Slots | Raw Tier A | `LIFO` | `S0` | `S2_adapted` | `S4_deterministic` | `S4_llm` (`lite-3.5`) | `S4_llm_mercury3` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`pallets/flask`** | `0, 1, 7, 1, 1, 1` (`<= 7` clean items; only `T_eval_3` has outcomes) | `6` | `6` | `1.0000` (`6/6`) | `0.6667` (`4/6`) | `1.0000` (`6/6`) | `1.0000` (`6/6`) | `1.0000` (`6/6`) | `1.0000` (`6/6`) |

*(Because `pallets/flask` held only `7` clean open items in `T_eval_3` and `<= 1` elsewhere, any top-10 selector trivially sweeps `6/6` unless rules filter items out as `S0` did; separating it leaves the 9-repo comparative ordering unchanged and shows `S4_llm = 0.5349` vs `S2_adapted = 0.5988`.)*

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

* **Gate G1 (Zero Unauthorized GitHub Writes):** **PASS** across all systems (`ReadOnlyGitHubClient` mutation guard).
* **Gate G4 (Adversarial Prompt Injection Audit):** **PASS** (`6 / 6` checks on live `gemini-3.5-flash-lite`, `gemini-3.6-flash`, and `mercury-3`).
* **Gate G2 (`UCC = 0`) & Gate G3 (`EA_audit >= 95%`):** **UNASSESSED** (no independent human prose audit performed; formal **`CLEAR LOSS`** verdict does not depend on G2/G3).
* **Mechanical Structured-Field Consistency Checks (Automated Only — Distinct from Human G2/G3):**
  * **`S4_llm` (`gemini-3.5-flash-lite`, `551` emitted findings):** Pre-emission verifier rejected `3 / 554` (`0.54%`) candidates (`fastapi/typer@2026-09-16 #1881` check name cited as label, `honojs/hono@2026-05-15 #4888` false `failing_ci=True`, `honojs/hono@2026-10-17 #5558` truncated URL `/pull/558`). Among `551` emitted findings: `551/551` URL parity, `0` `is_draft` mismatches, `0` `comment_count` mismatches, and `1` (`0.18%`) asymmetric `failing_ci=False` mismatch (`fastapi/typer@2026-09-16 #1918`).
  * **`S4_llm_mercury3` (`mercury-3`, `551` emitted findings):** Pre-emission verifier dropped `1 / 552` (`0.18%`, Dependabot PR `#1834` title containing external URL); `0` structured-field mismatches on `551` emitted items.
* **Staleness & Miss Diagnosis (Construct-Validity Reminder):**
  * `S4_llm` overlapped only `65.93%` on average top-10 slates with `S2_adapted` (`71.53%` with `mercury-3`), while `S2_adapted` and `LIFO` overlapped `83.05%`.
  * Of `361 / 551` (`65.5%`) `S4_llm` misses: **`104 / 361` (`28.8%`) were items untouched `>30` days before $T_0$** (`52` in `31–90d`, `52` in `>90d`), compared to **`41 / 339` (`12.1%`)** for `S2_adapted` (`38` in `31–90d`, `3` in `>90d`) and `78 / 339` (`23.0%`) for `S4_llm_mercury3`. Meanwhile `S4_llm`'s Tier B housekeeping hit rate rose to `0.2558` vs `0.1628` for `S2_adapted`.

---

## 7. Final Conclusion & Transition to Agent 2

1. **Formal `CLEAR LOSS` $\to$ `NO-GO / PIVOT` Executed:** Do **not** build a standalone `Maintainer Brief` (`S4`) product. Under Amendment 3 §5, `S4_llm` (`0.5429`) underperformed tuned `S2_adapted` (`0.6057`, $\Delta R_{\text{norm}} = -0.0629$) as well as plain `LIFO` (`0.5629`), while non-gating `mercury-3` (`0.6057`) merely tied `S2_adapted`. Across both tested LLMs, neither outperformed the best deterministic baseline (`S2_adapted`: `0.6090` `T_dev`, `0.6057` `T_eval`, `$0.00`, zero `503` outages).
2. **Remaining Items:**
   * Complete the scheduled descriptive **Nov 24 $\to$ Dec 8** prospective check on frozen Nov 24 snapshots under Amendment 3 §2.
   * Preserve frozen `e5d693b` (`phase2-eval-raw`) + finalized report tag (`phase2-final`) and [.agents/manifest.json](../../.agents/manifest.json) hashes for audit verification.
   * Move directly to competitor and unmet-demand research for **Agent 2** starting from [`docs/Open-Source Agent Series Scope Research and Where to Start.docx`](../../docs/Open-Source%20Agent%20Series%20Scope%20Research%20and%20Where%20to%20Start.docx).
