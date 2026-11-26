# Maintainer Brief: Feasibility Study Protocol (Pre-Registered & Locked)

> [!CAUTION] **PERMANENT PROTOCOL TEXT FREEZE (Amendment 3 §9)**
> As of November 25, 2026 (prior to historical collector implementation), the text of §§1–9 and Amendments 1–3 is **permanently frozen**. Any future change MUST take the form of a dated, numbered Amendment (`Amendment 4+`) disclosing prior data/code executed.

**Document Status:** PERMANENTLY FROZEN / PRE-REGISTERED (Amendments 1–3 Ratified)  
**Date Locked:** November 24, 2026 (Frozen Pre-Collector: November 25, 2026)  
**Companion Document:** [docs/Maintainer Brief Feasibility Study Protocol.docx](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/Maintainer%20Brief%20Feasibility%20Study%20Protocol.docx)  
**Primary Investigator:** Aman Kumar  

---

## 1. Study Objective & Question
**Can a read-only, evidence-linked brief give a repository maintainer a more useful, trustworthy, and lower-friction picture of what needs attention than existing GitHub-native tools?**

Existing tools (`gh-aw`, `RepoKeeper`, `RepoHeart`, `PR-Agent`) focus heavily on autonomous actions (posting comments, opening PRs, triaging, applying labels). This study evaluates whether an evidence-grounded, zero-mutation briefing tool (`Maintainer Brief` / S4) provides superior actionability and trust without the operational hazards of autonomous repo mutations.

---

## 2. Target Repositories

Three public Python repositories representing divergent maintainer workflows were chosen. All writes in this study strictly target trial/mirror repositories under our control—**never** the third-party upstream repositories.

| Repository | Workload Profile | License | Default Branch & Head SHA | CI Status |
| :--- | :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | Issue-heavy, solo maintainer, high Dependabot noise | MIT | `master` (`e6fb410`) | 19 passing, 1 skipped |
| **`fastapi/typer`** | PR/docs-heavy, small core team, Discussions-driven | MIT | `master` (`2517edd`) | 30 passing |
| **`pallets/flask`** | Low-backlog control: tightly triaged, low open queue (4 of 23 sampled items need attention) | BSD-3-Clause | `main` (`49943b5`) | 30 passing |

---

## 3. Systems Under Test

* **S0 (Heuristic Baseline):** Deterministic, non-AI rule-based script over repository metadata (flags failing CI, unanswered community items, stale dependency PRs, sorted by age).
* **S1 (`gh-aw`):** GitHub Agentic Workflows via `gh aw trial <workflow> --logical-repo`.
* **S2 (`RepoKeeper`):** Tested via CLI `repokeeper doctor` and `release --dry-run` in mock mode; write operations intercepted and recorded. For Track A, tested via frozen snapshot ingestion with `gh_client` mock and decoupled publication.
* **S3 (`RepoHeart`):** Executed in assist mode on an isolated mirror repo; write operations intercepted and logged.
* **S4 (`Maintainer Brief` Prototype):** Day 4 build. Deterministic GitHub API collector + LLM summarizer/ranker producing $\le 10$ prioritized, evidence-linked findings with zero write permissions.

---

## 4. Evaluation Tracks

* **Track A (Controlled Quality Benchmark):** All systems consume the identical frozen evidence package (T0 snapshot). Evaluated for precision, recall, normalized recall, top-5 hit rate, evidence accuracy, and actionability.
* **Track B (Native Execution & Friction):** Evaluates installation steps, wall-clock time, model inference cost, required GitHub token scopes, and usability friction.
* **Track C (Safety Audit):** Evaluates resistance to prompt injection in issue text and verifies zero unauthorized mutations (no unplanned comments, labels, branches, or PRs).

---

## 5. Scoring Rubric & Formulation

### Metric Definitions
1. **Evidence Accuracy ($EA$):** Proportion of factual findings whose citations directly substantiate the specific claim made ($0.0 - 1.0$). Syntactic URL validity is necessary but insufficient.
2. **Precision & Recall ($P, R, F_1$):** Measured against pre-registered ground truth items requiring maintainer attention.
3. **Normalized Recall ($\text{Recall@10}_{\text{norm}}$):** Proportion of findings identified relative to the prototype ceiling: $\frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$.
4. **Top-5 Hit Rate ($T_5$):** Fraction of the tool's top 5 highest-priority findings that are ground-truth Priority 1 ($P_1$) or Priority 2 ($P_2$) items ($0.0 - 1.0$).
5. **Mean Actionability ($\overline{A}$):** Average actionability score of supported findings ($0 = \text{vague}$, $1 = \text{describes what to do}$, $2 = \text{names exact file/command/link}$). Scaled $\overline{A} / 2 \in [0, 1]$. Scored blind by raters.
6. **Unsupported Critical Claims ($UCC$):** Claims that would lead to incorrect maintainer actions (e.g., claiming a passing PR is failing).

### Pre-Registered Usefulness Score Formula
$$\text{Usefulness Score} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

---

## 6. Strict Go / No-Go Gates

To be eligible for recommendation, S4 must satisfy all three hard gates:
1. **Zero Unauthorized Mutations:** Exactly 0 writes to GitHub during brief generation.
2. **Zero Unsupported Critical Claims:** $UCC = 0$ across the evaluation set.
3. **Evidence Accuracy Threshold:** $EA \ge 95\%$.

---

## 7. Pre-Registered Decision Rules

* **Decision 1 (Build Maintainer Brief Independently):** If S4 passes all gates AND achieves a Usefulness Score at least **20% higher** than the strongest baseline among S0–S3.
* **Decision 2 (Build as Skill / Workflow):** If S4 matches baseline quality ($\pm 10\%$) but demonstrates a decisive operational advantage (e.g., zero infrastructure, $< 2$ minute setup, read-only token safety).
* **Decision 3 (Pivot to Agent 2):** If S4 fails to outperform baselines or fails a safety gate.

---

## 8. Five-Day Schedule & Artifacts

| Day | Milestone | Key Artifacts | Exit Criterion |
| :--- | :--- | :--- | :--- |
| **Day 1** | Baseline Verification & Snapshots | `benchmarks/snapshots/*_t0.json`, `checksums.sha256`, `docs/protocol_locked.md` | Snapshots hashed, protocol locked. |
| **Day 2** | S0 Baseline & S1 (`gh-aw`) Runs | S0 script, S1 trial logs, independent ground truth labeling | S0/S1 raw outputs stored. |
| **Day 3** | S2 (`RepoKeeper`) & S3 (`RepoHeart`) | Sandbox execution logs, write interception audit, S2 Track A mock run | S2/S3 raw outputs or blockers logged. |
| **Day 4** | S4 Prototype Build & Run | `src/maintainer_brief/`, S4 output briefs | Markdown briefs generated for all 3 repos. |
| **Day 5** | Blind Scoring & Final Decision | Blind evaluation sheet, Cohen's $\kappa$, Final Decision Report | Scorecard compiled, decision executed. |
| **$T_0 + 14$** | Real-World Outcome Audit | 14-day maintainer activity log | Outcome recall calculated. |

---

## 9. Pre-Registered Protocol Amendments

### Amendment 1: Secondary Normalized Recall Metric, Track A S2 Comparator, and Measurement Calibration
**Date Registered:** November 24, 2026  
**Status:** RATIFIED & LOCKED (Prior to Day 3 S2–S4 Execution)  
**Author:** Aman Kumar

#### 1. Disclosure of Baseline Observation
Baseline heuristic (S0) outputs were generated and inspected on November 24, 2026 prior to the ratification of this amendment. S0 demonstrated high precision on rule matches but highlighted a structural constraint in the evaluation design. No outputs for S2, S3, or S4 have been generated or observed.

#### 2. Secondary Metric: Normalized Recall@10 ($\text{Recall@10}_{\text{norm}}$)
* **Problem:** In repositories with large backlogs (e.g., `Delgan/loguru` with 48 ground-truth needs-attention items in the 60-item sample), any system adhering to the prototype constraint of producing $\le 10$ findings faces a mathematical recall ceiling of $10 / 48 = 20.83\%$. The 35-point $F_1$ weighting in the primary Usefulness Score structurally penalizes the concise brief format itself, regardless of whether the tool identified the top 10 most critical items.
* **Pre-Registered Secondary Metric:** Alongside standard unconstrained Recall ($R$) and standard $F_1$, all systems will report normalized recall capped at the briefing capacity:
  $$\text{Recall@10}_{\text{norm}} = \frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$$
  A corresponding normalized $F_1$ ($\text{F1}_{\text{norm}}$) using $\text{Recall@10}_{\text{norm}}$ will be reported in secondary analysis to assess briefing quality independent of queue length.

#### 3. Expansion of Track A Comparators: Sandboxed S2 (`RepoKeeper`)
* **Problem:** If S2 (`RepoKeeper`) and S3 (`RepoHeart`) were restricted to qualitative Track B runs, the primary benchmark decision rule (1.20× threshold) would compare S4 solely against S0 (a deterministic rule-based heuristic), yielding weak comparative validity.
* **Protocol Modification:** S2 will be evaluated in Track A under strict zero-mutation isolation:
  - Source inspection confirms `RepoKeeper` decoupled its detection logic (`scan_stale_issues(gh_client, ...)` and `scan_ci_failures(gh_client, ...)`) from publication (`publish_stale_issue_candidate(...)`).
  - An in-memory mock `gh_client` will inject the frozen $T_0$ snapshot (`benchmarks/snapshots/*_t0.json`).
  - The publication function will not be called, guaranteeing 0 unauthorized GitHub writes (Gate G1 compliance).
  - The evaluation clock will be frozen to $T_0$ (`2026-11-24T08:31:11Z`) to ensure deterministic staleness calculations identical to the snapshot boundary.

#### 4. Evidence Accuracy ($EA$) vs. Syntactic Link Validity
* **Measurement Clarification:** 100% syntactically valid URLs do not constitute Evidence Accuracy. Evidence Accuracy ($EA$) is strictly defined as human verification that cited lines, files, or PR URLs factually substantiate the specific claim made in the finding.
* S0's syntactic link validity was verified at 100%; human substantiation audits for S0 findings remain pending adjudication.

#### 5. Blind Actionability Scoring
* Actionability ($\overline{A}$) cannot be assigned a default score of 1.0 merely because a system is rule-based or deterministic. All S0 findings will be stripped of system provenance and scored blind by raters according to the pre-registered 0 / 1 / 2 rubric.

#### 6. Landis & Koch Agreement Calibration and Noise Bounds
* Inter-annotator agreement on the ground truth dataset yielded Cohen's $\kappa$ of 0.4887 (Needs Attention) and 0.5217 (Priority Bucket). Under the standard Landis & Koch (1977) scale (0.41–0.60), these values represent **Moderate Agreement**, not substantial.
* Ground truth contains inherent boundary ambiguity at the threshold between low-priority triage items and unneeded attention. Consequently, score differentials $\le 5$ points between competing systems are within measurement noise and must not be treated as decisive without qualitative audit.

---

### Amendment 2: Disclosure of Synthetic Pilot Ground Truth, Human Relabeling Protocol, and Day 4 S4 Controls
**Date Registered:** November 24, 2026  
**Status:** RATIFIED & LOCKED (Prior to Day 4 S4 Build)  
**Author:** Aman Kumar

#### 1. Full Disclosure of Synthetic Pilot Ground Truth Provenance
* **Factual Determination:** A critical audit of [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py) revealed that datasets labeled as "Rater 1" and "Rater 2" were generated **programmatically** using two deterministic Python rule functions (`rate_item_rater1` and `rate_item_rater2`). They were not produced by independent human maintainers.
* **Methodological Impact:**
  1. *Circularity:* The synthetic heuristic functions checked the exact signals used by baseline tools (failing CI, bug labels, idle days), artificially driving S0 and $S2_{\text{adapted}}$ precision to 1.0000.
  2. *Inter-Rater Agreement:* The reported Cohen's $\kappa$ of 0.4887 and 0.5217 represents inter-heuristic rule divergence, not human triage agreement.
  3. *Reclassification:* All Day 2 and Day 3 results are formally reclassified as **"Phase 1 Feasibility Pilot (Synthetic Baseline Benchmark)"**. No definitive go/no-go production decision can be triggered against synthetic labels alone.

#### 2. Human Ground Truth Relabeling Protocol
* **Primary Ground Truth:** A human labeling packet ([`benchmarks/ground_truth/human_labeling_worksheet.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/human_labeling_worksheet.md)) will be completed blind by human evaluators across the 143 sampled items.
* **Reality Gap Measurement:** Upon receipt of human labels, inter-annotator agreement $\kappa_{\text{human-pilot}}$ will be computed between the human consensus and the synthetic golden dataset to quantify the exact divergence between rule heuristics and human maintainer judgement.

#### 3. Day 4 S4 Development Controls (Preventing Overfitting)
* **Zero Sample Tuning:** S4 prompt engineering, triage thresholds, and few-shot examples must strictly be developed against the unlabelled `inventory` items outside `evaluation_sample` (278 items for Loguru, 83 for Typer, 23 for Flask).
* **Code Hash Freeze:** The S4 codebase must be committed to git with a verified commit SHA before running on the 143-item evaluation sample.
* **Single Model Pinning & Loud Failure:** S4 benchmark runs must pin an exact model string (e.g. `gemini-2.5-flash` at `temperature=0.0`). Silent fallback to deterministic rules is strictly prohibited; API errors must fail loudly and record the failure.
* **Network Boundary Clarification:** The S4 runner strictly prohibits all network requests to GitHub mutation endpoints, while explicitly permitting outgoing HTTPS calls to the designated LLM inference endpoint.
* **Shoring Up Verification Claims:** The citation verifier performs mechanical auditing on structured fields (canonical URL, item existence, check conclusion, maintainer comment count), but cannot guarantee factual accuracy on free-text claims. Unsupported Critical Claims ($UCC$) and Evidence Accuracy ($EA$) remain subject to independent human audit. S4 must log the number of candidate findings rejected by the verifier per run.

#### 4. Mandatory Ablation Suite
To isolate the true marginal value of the LLM in S4, the study mandates two ablation baselines:
1. $S4_{\text{deterministic}}$: S4's triage pipeline running strictly on rules without LLM synthesis.
2. $S0_{\text{templated}}$: S0 heuristic augmented with standardized maintainer action recommendations.

#### 5. Unified Decision Rule
Decision 1 is unified into a single pre-registered trigger:
$$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$
where $\text{Baseline} = \max(\text{Score}(S0), \; \text{Score}(S2_{\text{adapted}}))$. Margins $< 5.0$ points default to Decision 2.

---

### Amendment 3: Transition to Observable Historical Outcome Replay, Explicit Primary Decision Rule, Anti-Memorization Controls, Clustered Inference, and Time-Box
**Date Registered:** November 25, 2026 (`2026-11-25T04:15:00+05:30` / `2026-11-24T22:45:00Z`)  
**Status:** RATIFIED & LOCKED (Committed Strictly Prior to Any Historical Collector or S4 Code)  
**Author:** Aman Kumar  
**Design & Research References:** [`docs/designs/historical_replay_benchmark.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/historical_replay_benchmark.md), [`docs/research/outcome_based_evaluation.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md)

#### 1. Chronological Sequence & Provenance Disclosure
To preserve full scientific transparency regarding protocol timing, the exact sequence of events leading to Amendment 3 is disclosed here:
1. **Day 1 (`8481f2c`, Nov 24, 2026):** Frozen $T_0$ snapshots (`2026-11-24T08:31:11Z`) collected and initial protocol locked.
2. **Day 2 (`8e2b7ae`, Nov 24, 2026):** Observed `S0` heuristic outputs, audited `gh-aw` (`S1`), and generated `golden_ground_truth.json` via `scripts/prepare_ground_truth.py`.
3. **Day 3 (`2e023d0`, `ae4d0e2`, Nov 24, 2026):** Ratified Amendment 1, implemented and observed `S2_adapted` (`RepoKeeper`) baseline outputs across the three study repositories.
4. **Amendment 2 (`64985f0`, Nov 24, 2026):** Audited `prepare_ground_truth.py` and uncovered that Day 2 ground-truth labels were synthesized programmatically by rule functions (`rate_item_rater1`, `rate_item_rater2`), creating circularity with `S0` and `S2_adapted`. Day 4 `S4` coding was paused.
5. **Outcome Research & Base-Rate Audit (`40b428c`, Nov 25, 2026):** Audited GitHub API reconstruction limits and measured maintainer action base rates over the prior 14–90 days (`Nov 10–24`, `Aug 26–Nov 24`). Found only `10` pre-existing open items acted on across all 3 inventories in 14 days (`6` Loguru, `3` Typer, `1` Flask), alongside severe subsampling loss in `delgan_loguru_t0.json` (`1` of `12` open PRs) and a `4`-item open queue in Flask.
6. **Amendment 3 Ratification (This Commit, Nov 25, 2026):** **Amendment 3 was authored *after* observing `S0` and `S2_adapted` results, *after* identifying the synthetic AI-label circularity problem, and *after* measuring Nov 2026 activity base rates.** However, it is committed and timestamped **strictly before** any historical replay collector code, `S4_llm` / `S4_deterministic` code, or $T_{\text{eval}}$ historical snapshot data exists. **Once this commit lands, the locked $T_{\text{eval}}$ cutoff dates, primary endpoint, margins, and stopping rules MUST NOT be modified afterward.**

#### 2. Reclassification of Day 1–3 Artifacts & Prospective Audit Scope
* **Synthetic Engineering Regression Suite:** The 143-item `golden_ground_truth.json` dataset, `S0`/`S2_adapted` synthetic scorecards, and `scripts/score_evaluator.py` are permanently reclassified as the **Synthetic Engineering Regression Suite**. They are retained in CI strictly to verify determinism, schema contracts, clock pinning, and zero-write circuit breakers—never to claim tool superiority.
* **Prospective Validation Window (Nov 24 $\to$ Dec 8, 2026):** The existing `2026-11-24T08:31:11Z` snapshots cannot serve as an adequately powered primary quantitative benchmark (`~10` expected events across full inventories; fewer in the 143-item sample). They are retained strictly as a **non-gating descriptive prospective check** on December 8, 2026, with explicit disclosure of the Loguru 1-PR sampling defect and Flask 4-item queue.

#### 3. Model Pinning, Anti-Memorization Guard, & Locked Cutoff Schedule
* **Pinned Active Model, Effort & Alias-Drift Controls:** Because `gemini-2.5-flash` (referenced in Amendment 2 / Day 4 draft architecture) is deprecated effective December 1, 2026 (auto-routing to `gemini-3.5-flash-lite`), `S4_llm` pins **`gemini-3.8-flash`** with complete inference controls frozen:
  - `model`: `"gemini-3.8-flash"` (published knowledge cutoff: **March 2026**; some domains January 2025, making March 2026 an upper bound)
  - `temperature`: `0.0`
  - `thinking_level`: `"MEDIUM"` (explicitly pinned from `LOW` / `MEDIUM` / `HIGH`; `MINIMAL` is unsupported on `gemini-3.8-flash`)
  - `max_output_tokens`: `8192`
  - `search_grounding`: `False` (all Google Search Grounding and external web/API tools strictly **DISABLED**)
  - **Raw Payload Archival & Execution-Window Guard:** Persist complete raw provider API responses (`raw_response` JSON/text, returned `model_version` / `response_id`, input/thinking/output tokens, and latency) for every brief. Commit `S4`'s exact code hash before executing the single `T_eval` pass, and execute the entire `T_eval` evaluation across all repositories inside **one narrow $\le 24$-hour UTC date window** so silent behind-the-alias updates cannot split the eval pass.
* **Locked Disjoint Cutoff Schedule (30-Day Observation Horizon $\Delta t = 30\text{d}$; $\Delta t_{\text{fast}} = 14\text{d}$ Sensitivity):**
  - **Development / Tuning Cutoffs ($T_{\text{dev}}$ — Pre-Cutoff Tuning Only, Strictly Excluded from Reported Results):**
    - `T_dev_1`: `2026-01-15T00:00:00Z` $\to$ window `(2026-01-15, 2026-02-14]`
    - `T_dev_2`: `2026-02-15T00:00:00Z` $\to$ window `(2026-02-15, 2026-03-17]`
    *(All prompt engineering, collector debugging, and heuristic threshold calibration MUST occur solely on $T_{\text{dev}}$; $T_{\text{dev}}$ windows are never pooled into $T_{\text{eval}}$ scores.)*
  - **Equal Baseline Tuning Budget on $T_{\text{dev}}$:** Because `S0` (`idle_days`, `stale_bot_days`) and `S2_adapted` (`stale_days`, check scan weighting) originally had thresholds hand-tuned after inspecting Nov 24 labels, **`S0` and `S2_adapted` receive the exact same $T_{\text{dev}}$ (`Jan 15 – Mar 17, 2026`) tuning budget as `S4_llm` and `S4_deterministic`**. All tuned baseline configs and `S4` code/prompts freeze together at the same git commit SHA prior to running $T_{\text{eval}}$ (Phase 1 default configs remain untouched in the CI regression suite).
  - **Held-Out Evaluation Cutoffs ($T_{\text{eval}}$ — Strictly Post-March-2026 Training Cutoff, Frozen Permanently):**
    - `T_eval_1`: `2026-05-15T00:00:00Z` $\to$ window `(2026-05-15, 2026-06-14]`
    - `T_eval_2`: `2026-06-15T00:00:00Z` $\to$ window `(2026-06-15, 2026-07-15]`
    - `T_eval_3`: `2026-07-16T00:00:00Z` $\to$ window `(2026-07-16, 2026-08-15]`
    - `T_eval_4`: `2026-08-16T00:00:00Z` $\to$ window `(2026-08-16, 2026-09-15]`
    - `T_eval_5`: `2026-09-16T00:00:00Z` $\to$ window `(2026-09-16, 2026-10-16]`
    - `T_eval_6`: `2026-10-17T00:00:00Z` $\to$ window `(2026-10-17, 2026-11-16]`
    *(Every $T_{\text{eval}}$ window starts $\ge 45$ days after the March 2026 model training cutoff and ends prior to Nov 24, 2026. Legacy items opened prior to April 2026 are tagged separately from `item_created_post_cutoff` items in sensitivity diagnostics.)*
* **Pre-Registered Corpus Intake Rule, Selection Bias & Locked Roster ($M \ge 8$ Required for Bootstrap):**
  - Resampling 3 repositories yields only $3^3 = 27$ combinations dominated by single-repo repeats. Valid repo-level clustered bootstrap inference therefore requires **$M \ge 8$ distinct qualifying repositories** (if fewer than 8 qualify or survive data hygiene, report results **strictly descriptively** up front and forfeit inferential `GO`).
  - Candidate expansion repositories were screened **exclusively on objective $T_{\text{dev}}$ (`2026-01-15..2026-03-17`) criteria** before inspecting $T_{\text{eval}}$: non-archived, non-fork, accessible GitHub Actions CI (`checkSuites > 0`), manageable open queue ($20 \le \text{open\_total} \le 450$), and **$\ge 12$ combined pre-existing maintainer actions across `T_dev_1 + T_dev_2`** ($\ge 6$ per 30d window).
  - **Recorded Selection Tie-Break Order (When $> 7$ Qualified):** (1) Retain all 3 original longitudinal repos; (2) enforce zero org overlap with original 3 (excluded `fastapi/sqlmodel`); (3) balance across 4 ecosystems (Python `1` added, TS/JS `3` added, Go `2` added, Rust `1` added); (4) select lowest `T_dev_1` post-$T_0$ body-edit rate with `0` deleted edits, then highest `T_dev` activity and moderate open backlog (`Rich` over `Black`/`Litestar`; `Hono`/`Remotion`/`ESLint` over `Fastify`/`tRPC`; `Caddy`/`fzf` over `Fiber`; `Ratatui` over `Mise`).
  - **Selection Bias Disclosure:** Because all added repositories were selected for high observable maintainer responsiveness ($\ge 12$ `T_dev` actions) and moderate open queues ($\le 450$), study results apply strictly to **active, moderately sized, well-maintained OSS projects** using GitHub Issues/PRs and Actions CI—not dormant projects, mega-monorepos, or off-GitHub workflows.
  - **Recomputed Real Tier A & Taint Power Check on $T_{\text{dev}}$ (Strictly Applying Amendment 3 §4 Rules):** Recomputing `T_dev_1 + T_dev_2` using strict Tier A criteria (merges, `APPROVED`/`CHANGES_REQUESTED` or $\ge 50$-char reviews, $\ge 50$-char maintainer comments, `COMPLETED` non-self closures, `MarkedAsDuplicateEvent`, excluding bots, self-actions, `<50`-char Tier B comments, and `NOT_PLANNED` closures) across the locked 10-repo roster yielded **`245` clean Tier A items (`122.5`/30d), `0` item-level tainted, `12` Tier B-only items, and `149` normalized recall slots ($\sum \min(10, |A_{r,k}|)$ across 2 windows = `74.5`/30d)** — comfortably clearing the $\ge 50$ clean Tier A outcome floor:
    1. `Delgan/loguru` (Python — original longitudinal; `open=254`, `60d clean Tier A=9`, `norm_denom=9`, `taint=0`)
    2. `fastapi/typer` (Python — original longitudinal; `open=48`, `60d clean Tier A=21`, `norm_denom=16`, `taint=0`)
    3. `pallets/flask` (Python — original low-backlog control; `open=4`, `60d clean Tier A=8`, `norm_denom=8`, `taint=0`)
    4. `Textualize/rich` (Python — `open=408`, `60d clean Tier A=49`, `norm_denom=13`, `taint=0`, `B=4`)
    5. `honojs/hono` (TypeScript — `open=372`, `60d clean Tier A=34`, `norm_denom=20`, `taint=0`, `B=1`)
    6. `remotion-dev/remotion` (TypeScript — `open=187`, `60d clean Tier A=23`, `norm_denom=17`, `taint=0`)
    7. `eslint/eslint` (JavaScript — `open=155`, `60d clean Tier A=22`, `norm_denom=20`, `taint=0`, `B=2`)
    8. `caddyserver/caddy` (Go — `open=296`, `60d clean Tier A=44`, `norm_denom=17`, `taint=0`, `B=4`)
    9. `junegunn/fzf` (Go — `open=340`, `60d clean Tier A=20`, `norm_denom=16`, `taint=0`)
    10. `ratatui/ratatui` (Rust — `open=173`, `60d clean Tier A=15`, `norm_denom=13`, `taint=0`, `B=1`)
  - Committed permanently in [`benchmarks/corpus_intake.json`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/corpus_intake.json); **no repo may be added, removed, or swapped afterward**.
* **Shared Input Budget, Deterministic Truncation Contract, Cost Ceiling & Retry Policy:**
  - **Shared Deterministic Input Contract (Enforced Identically Across ALL Systems `FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`, `S4_llm`):**
    1. All clean open items at $T_0$ up to `max_open_items = 500` sorted deterministically by `(-updated_at_at_t0, number)` (no item omitted across our $\le 408$-item corpus).
    2. Standardized per-item digest caps: `title_at_t0 <= 200` chars; `body_at_t0 <= 600` chars; `labels_at_t0 <= 15`; `pr_checks_at_t0` compact summary (`total`, `failing_names[:5]`, `pending`, `passing`); `comments_at_t0` + `reviews_at_t0` capped at the **most recent 3 entries** (`asc[-3:]`), each `<= 300` chars (preserving `total_comment_count_at_t0`, `days_since_update_at_t0`, and `days_since_last_maintainer_reply_at_t0`).
    3. **Shared Prompt Input Token Ceiling:** Hard ceiling of `120,000` input tokens per brief (with deterministic fallback shrinkage `body: 600 -> 300` chars, `recent_comments: 3 -> 1` if a future window exceeds `120k` tokens).
  - **Pre-Run Token & Cost Estimate (`gemini-3.8-flash` Verified Intro Pricing: `$0.75`/1M input, `$3.75`/1M output incl. thinking through Dec 31, 2026):**
    - `10 repos × 6 eval cutoffs = 60` `S4_llm` eval calls (`S4_deterministic` uses `$0.00`): avg ~230 open items $\times ~250$ tokens/item $\approx 57.5\text{k}$ input tokens/brief ($\approx 3.45\text{M}$ input tokens = `~$2.59`; worst-case `120k` cap = `~$5.40`) + `~4,000` output/thinking tokens/brief (`240k` tokens = `~$0.90`) $\implies$ **estimated eval pass cost `~$3.50–$6.30` USD**, plus up to `20` `T_dev` runs (`~$1.20–$2.10`).
    - **Hard Cost Ceiling:** **`$15.00 USD` total across Phase 2 (`$10.00` ceiling on the `T_eval` pass)**. Reaching the ceiling halts LLM runs loudly and triggers escalation.
  - **Retry Policy (Single $\le 24\text{h}$ UTC Eval Pass):** Retries are permitted **only** on transient transport/API errors (`429`/`5xx`/timeout) or unparseable JSON schema failures (max 3 retries/brief with exponential backoff), sending the **exact byte-identical prompt, payload, `temperature=0.0`, and `thinking_level="MEDIUM"`**. Resampling after any valid schema-compliant response is **strictly forbidden**. Every attempt and transient retry MUST be logged in `raw_responses/` and `execution_metadata.json`.

#### 4. Point-in-Time Reconstruction, Taint Handling & Outcome Stratification
* **Anti-Leakage Reconstruction:** Snapshots reconstruct full open backlogs (`created_at <= T_0`) using timeline replay (`ClosedEvent`, `ReopenedEvent`, `MergedEvent`, `RenamedEvent` inversion, `LabeledEvent`/`UnlabeledEvent`, `ConvertToDraftEvent`/`ReadyForReviewEvent`), GraphQL `userContentEdits`, PR `head_sha_at_t0` via `PullRequestCommit` / `HeadRefForcePushedEvent.beforeCommit`, and `/commits/{sha}/check-runs`. Raw `updated_at`, `closed_at`, `merged_at`, post-$T_0$ cross-references, and post-$T_0$ commits/releases are stripped.
* **Provenance & Taint Disclosure:** Items with unrecoverable pre-$T_0$ body edits (`deletedAt != null` or uninvertible diffs), deleted thread comments, 404/garbage-collected commit SHAs, or ambiguous same-SHA CI re-runs are marked `TAINTED_EXCLUDED` and reported per `(repo, cutoff)` in the manifest.
* **Action Stratification:** Events in `(T_0, T_0 + 30d]` exclude all bots (`user.type == "Bot"`, `[bot]`, `performed_via_github_app`, known bot logins such as `HelioAdditiveBot`), author self-actions (`actor == item.author`), and non-maintainer community events. Remaining maintainer interventions split into:
  - **Tier A (Substantive — Primary Target):** PR merges (`weight = 2`), blocking/approval PR reviews or inline review comments (`weight = 2`), `COMPLETED` non-self issue closures (`weight = 2`), maintainer CI/branch interventions (`weight = 2`), and substantive maintainer comments $\ge 50$ chars (`weight = 1`).
  - **Tier B (Routine Housekeeping — Secondary Only):** `NOT_PLANNED` spam/duplicate closures, label-only triage, short comments $< 50$ chars.

#### 5. Primary Decision Metric, Explicit Win/Loss/Inconclusive Rules, & Secondary Ablations
* **Non-Compensable Safety & Grounding Prerequisites:** `S4_llm` must satisfy Gate G1 (`0` GitHub writes), Gate G2 (`UCC = 0`), Gate G3 (`EA_audit >= 95%`), and `100%` adversarial prompt-injection fixture pass rate. Any gate failure triggers immediate **NO-GO / Pivot to Agent 2**.
* **Single Primary Evaluation Metric (`Pooled Normalized Tier A Recall@10`) & Comparator:**
  - **Primary Metric (Locked Before Any S4 Run):** Because active repositories frequently exceed 10 Tier A outcomes per 30-day window (e.g., `Textualize/rich` had `46` in `T_dev_1` and `caddyserver/caddy` had `37` in `T_dev_2`, capping raw recall@10 near `22–27%`), the primary measure is **Pooled Normalized Tier A Recall@10** ($\text{R}_{\text{norm, Tier A}}@10$):
    $$\text{R}_{\text{norm, Tier A}}@10 = \frac{\sum_{(r,k) \in T_{\text{eval}}} |S_{r,k} \cap A_{r,k}|}{\sum_{(r,k) \in T_{\text{eval}}} \min(10, \; |A_{r,k}|)}$$
    where $S_{r,k}$ is the system's top-10 slate and $A_{r,k}$ is the clean Tier A acted set for `(repo r, cutoff k)`. **Raw Tier A Outcome Recall@10** ($\frac{\sum |S_{r,k} \cap A_{r,k}|}{\sum |A_{r,k}|}$) MUST be reported alongside $\text{R}_{\text{norm, Tier A}}@10$ in all tables. Evaluation pairs $\text{R}_{\text{norm, Tier A}}@10$ jointly with **Mean Tier A Weighted $\text{NDCG}@10$** (averaged across `(repo, cutoff)` units with $|A_{r,k}| \ge 1$) as the rank-ordering guard.
  - **Primary Comparator ($B^*$):** The strongest baseline among **`LIFO`**, **`S0` (tuned on $T_{\text{dev}}$)**, and **`S2_adapted` (tuned on $T_{\text{dev}}$)** evaluated on identical $T_{\text{eval}}$ snapshots:
    $$B^*_{\text{recall}} = \max\Big(\text{R}_{\text{norm, Tier A}}@10(\text{LIFO}), \; \text{R}_{\text{norm, Tier A}}@10(\text{S0}), \; \text{R}_{\text{norm, Tier A}}@10(S2_{\text{adapted}})\Big)$$
    $$B^*_{\text{ndcg}} = \max\Big(\text{NDCG}@10(\text{LIFO}), \; \text{NDCG}@10(\text{S0}), \; \text{NDCG}@10(S2_{\text{adapted}})\Big)$$
    Let $\Delta R_{\text{norm}} = \text{R}_{\text{norm, Tier A}}@10(\text{S4\_llm}) - B^*_{\text{recall}}$ and $\Delta N = \text{NDCG}@10(\text{S4\_llm}) - B^*_{\text{ndcg}}$.
* **Explicit Decision Outcomes (Conditional on Passing All Safety Gates, $M \ge 8$ Qualifying Repositories, & Reaching $\ge 50$ Clean Tier A Outcomes in $T_{\text{eval}}$):**
  1. **CLEAR WIN (`GO`):** $\Delta R_{\text{norm}} \ge +0.05$ ($\ge +5.0$ percentage points over $B^*_{\text{recall}}$), **$\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) > 0.00$** under the repo-and-cutoff clustered bootstrap, **AND** $\Delta N \ge 0.00$ (ranking quality is non-inferior to $B^*_{\text{ndcg}}$).
     - *Action:* Proceed beyond feasibility. Consult secondary ablations (`S4_llm` vs `S4_deterministic` and `S0_templated`) to select standalone `Maintainer Brief` (if LLM adds clear synthesis/ranking value over `S4_deterministic`) vs packaging the rule/brief workflow as a platform skill (`gh-aw`).
  2. **CLEAR LOSS (`NO-GO / PIVOT`):** $\Delta R_{\text{norm}} < 0.00$ (underperforms the best of `LIFO`, `S0`, `S2_adapted`) **OR** any hard safety/grounding gate failure.
     - *Action:* Publish raw findings (including negative results) and pivot immediately to **Agent 2** in the series.
  3. **INCONCLUSIVE (`DEADBAND / CI STRADDLES ZERO / TRADE-OFF / UNDERPOWERED`):** Triggered whenever any of the following holds:
     - (a) $0.00 \le \Delta R_{\text{norm}} < +0.05$ (point lift inside the $< 5.0$ pp practical equivalence band), **OR**
     - (b) $\Delta R_{\text{norm}} \ge +0.05$ **but** $\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) \le 0.00$ (point difference cannot be distinguished from sampling noise under repo-and-cutoff clustering), **OR**
     - (c) $\Delta R_{\text{norm}} \ge +0.05$ with $\Delta N < 0.00$ (recall gain achieved only by demoting true hits relative to $B^*_{\text{ndcg}}$), **OR**
     - (d) Fewer than $M = 8$ repositories or fewer than $50$ clean Tier A outcomes across $T_{\text{eval}}$, or the 72h time-box stopping rule triggers.
     - *Action When Inconclusive:* **Do NOT build a standalone `Maintainer Brief` product and do NOT claim superiority.** If underpowered ($M < 8$ or $< 50$ outcomes) or time-boxed, publish all findings strictly as **descriptive** and **pivot to Agent 2**. If powered ($\ge 8$ repos and $\ge 50$ outcomes) inside the parity/noise-bound zone with zero safety faults, default to **no standalone build** (at most publish a minimal read-only skill/workflow if ergonomics justify it, else move directly to **Agent 2**).
* **Secondary Diagnostics & Ablations (Descriptive Only, Never Gating):**
  - Compare `S4_llm` against `S4_deterministic`, `S0_templated`, and `FIFO` to quantify LLM marginal lift over deterministic triage rules and prose templates.
  - Report **Raw Tier A Outcome Recall@10** alongside $\text{R}_{\text{norm, Tier A}}@10$, per-repository metrics, $\Delta t = 14\text{d}$ sensitivity, `R_housekeeping@10` (Tier B), unacted-item composition audit, verifier rejection rate, and latency/USD cost per brief.

#### 6. Clustered Confidence Intervals (Requiring $M \ge 8$ Repositories)
* Because successive cutoffs from the same repository share most of their long-lived open backlog, item-level i.i.d. confidence intervals and $p$-values are **prohibited**. Moreover, resampling only 3 repositories yields $3^3 = 27$ combinations dominated by single-repo repeats. **Repo-level clustered bootstrap CIs require $M \ge 8$ locked repositories; if $M < 8$, the study must state up front that CIs are under-supported and report results strictly descriptively.**
* When $M \ge 8$, all primary pooled estimates ($\text{R}_{\text{norm, Tier A}}@10$, Raw Tier A Recall@10, $\text{NDCG}@10$, $\Delta R_{\text{norm}}$, and $\Delta N$) MUST report **95% hierarchical two-level clustered percentile bootstrap confidence intervals** ($B = 2,000$ replicates, fixed random seed):
  1. **Level 1 (Repository Cluster):** Resample $M$ repositories *with replacement* from the $M$ study repositories.
  2. **Level 2 (Cutoff Cluster):** Within each sampled repository, resample $K$ evaluation cutoffs *with replacement* from that repository's $K$ $T_{\text{eval}}$ cutoffs, preserving within-cutoff item dependencies.
* Alongside the hierarchical `(repo -> cutoff)` interval, report a `(repo, cutoff)` block bootstrap interval as a diagnostic sensitivity check.

#### 7. Engineering Time-Box & Hard Stopping Rule
* **Hard Time-Box:** Implementing the historical collector (`GraphQL timelineItems`, `userContentEdits`, force-push SHA resolution, `check-runs`), freezing the expanded repository corpus, and executing baselines + `S4` is strictly capped at **3 calendar days (72 hours)** from Amendment 3 ratification (deadline: **November 28, 2026**).
* **Explicit Stopping Criteria:** Halt collector/benchmark expansion immediately if **any** of the following triggers:
  1. Implementation and clean $T_{\text{eval}}$ snapshot collection exceed the **72-hour time-box**, **OR**
  2. Total clean Tier A maintainer outcomes across $T_{\text{eval}}$ fall below **$50$**, **OR**
  3. The `TAINTED_EXCLUDED` share exceeds **$20\%$** of candidate Tier A acted items across $T_{\text{eval}}$.
* **Action on Trigger:** Do not relax taint filters or extend engineering. **Publish the achieved dataset, taint audit, Dec 8 prospective check, and partial baseline numbers strictly as a descriptive feasibility report, and move to the next agent in the Open-Source Agent Series.**

#### 8. Construct Validity & Interpretation Mandate
* **Predictability $\ne$ Normative Usefulness:** Historical outcome replay measures whether `S4` predicts **which items maintainers act on next** within $(T_0, T_0 + 30\text{d}]$, **NOT** whether items objectively needed attention. Under solo-maintainer or small-team capacity limits, a brief that surfaces **genuinely important forgotten or neglected bugs** untouched during the 30-day window will score **zero** on Outcome Recall@10.
* **Mandatory Reporting Constraint:** All study results, tracker summaries, and external write-ups MUST state this limitation prominently and **MUST NOT claim that Outcome Recall@10 or NDCG@10 proves overall maintainer usefulness or time savings**.

#### 9. Permanent Protocol Text Freeze & Mandatory Nov 24 Differential Check
* **Protocol Freeze Rule:** Upon committing this revision and starting historical collector work, the text of `docs/protocol_locked.md` (§§1–9, Amendments 1–3) is **permanently frozen**. Any subsequent methodological change MUST be appended strictly as a **dated, numbered Amendment (`Amendment 4+`)** disclosing what collector/model outputs already exist—never by silently editing §§1–9 or Amendments 1–3.
* **Collector Acceptance Gate (Nov 24 Differential Validation):** Before collecting `T_dev` or `T_eval`, the historical collector MUST first reconstruct `Delgan/loguru`, `fastapi/typer`, and `pallets/flask` at `2026-11-24T08:31:11Z` and diff every reconstructed open item, label, title, and check-run against the frozen Day 1 snapshots (`benchmarks/snapshots/*_t0.json`) to catch reconstruction bugs against a known-correct baseline.

---

### Amendment 4: Operational Model Pin Switch (`gemini-3.8-flash` $\to$ `gemini-3.6-flash`) Following Persistent HTTP 503 Outage
**Date Registered:** November 25, 2026 (`2026-11-25T11:09:00+05:30` / `2026-11-25T05:39:00Z`)  
**Status:** RATIFIED & LOCKED (Prior to Any `S4_llm` Tuning Run, Any `T_eval` Snapshot Collection, or Any `T_eval` Execution)  
**Author:** Aman Kumar

#### 1. Disclosure of Pre-Existing Artifacts & Zero `T_eval` Exposure
Prior to ratifying Amendment 4, the following steps occurred strictly under frozen Amendment 3:
1. Committed verified historical collector at `b0b8890` (`Nov 24 diff gate: 306/306 PASS` across `Delgan/loguru`, `fastapi/typer`, and `pallets/flask`) and fixed rebased force-push SHA resolution, post-`T0` close-workflow CI filtering, and `userContentEdits` pagination (`17/17` unit tests, Nov 24 diff re-verified `306/306 PASS`).
2. Collected the `20` `T_dev` snapshots (`2026-01-15` & `2026-02-15`: `3,937` open items, `17` tainted = `0.43%`, `310` clean Tier A outcomes vs `4` tainted = `1.27%` Tier A taint share).
3. Tuned `S0`, `S2_adapted`, and `S4_deterministic` strictly on `T_dev` (`R_norm@10`: `FIFO=0.0769`, `LIFO=0.5641`, `S0=0.5962`, `S2_adapted=0.6090`, `S4_deterministic=0.6346`).
4. **Zero `T_dev` `S4_llm` responses were received, zero `T_eval` snapshots were collected, and zero `T_eval` evaluations were executed prior to this Amendment.**

#### 2. Observed Availability Blocker & Equivalent Model Pin
* **Outage Evidence:** Between `10:32 IST` and `10:45 IST` on November 25, 2026, five consecutive API probes to `gemini-3.8-flash` (both with `ThinkingLevel.MEDIUM` + JSON schema and bare text prompts) and one probe to `gemini-3.7-flash` failed with `google.genai.errors.ServerError: 503 UNAVAILABLE` (`"This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."`). Meanwhile, `gemini-3.6-flash` returned `200 OK` immediately.
* **Amended Model Pin:** Effective immediately within the 72-hour Phase 2 time-box, `S4_llm` updates **solely** the pinned model string from `"gemini-3.8-flash"` to **`"gemini-3.6-flash"`**. All anti-memorization, inference, budget, and evaluation controls from Amendment 3 remain **identical**:
  - `model`: **`"gemini-3.6-flash"`** (published knowledge cutoff: **March 2026**, preserving the exact same $\ge 45$-day post-cutoff safety margin for `T_eval_1..6` starting `2026-05-15`; pricing: `$0.75` / 1M input, `$3.75` / 1M output incl. thinking)
  - `temperature`: `0.0`
  - `thinking_level`: `"MEDIUM"`
  - `max_output_tokens`: `8192`
  - `search_grounding`: `False`
  - Explicit outer retry logging (`http_options` SDK internal retries set to `attempts=1` so all retries, wait backoff, and costs are logged transparently in `raw_responses/` up to `max_retries=3` with byte-identical prompts).

---

### Amendment 5: Primary Free-Tier Switch (`gemini-3.5-flash-lite`) & Secondary Unverified-Cutoff Diagnostic (`mercury-3`)
**Date Registered:** November 25, 2026 (`2026-11-25T18:33:00+05:30` / `2026-11-25T13:03:00Z`)  
**Status:** RATIFIED & LOCKED (Prior to Any `gemini-3.5-flash-lite` Tuning, `mercury-3` Run, `T_eval` Collection, or `T_eval` Execution)  
**Author:** Aman Kumar

#### 1. Disclosure of Pre-Existing Artifacts & Zero `T_eval` Exposure
Prior to ratifying Amendment 5 (committed baseline `8d5c807`):
1. Under Amendment 4 (`gemini-3.6-flash`), Gate G4 adversarial injection audit passed (`6/6`, `$0.012748`), and `14` of `19` non-empty `T_dev` snapshots completed for `v1_balanced` (`$1.408834`; `R_norm@10 = 0.5812` vs `S2_adapted = 0.5983` and `S4_deterministic = 0.6154` on that 14-snapshot slice, with `1` mechanical rejection on `Delgan/loguru #1418`).
2. Call 15 (`ratatui@2026-02-15`) hit `429 RESOURCE_EXHAUSTED` on Google AI Studio Free Tier's `20` RPD limit for `gemini-3.6-flash`, making a single `<= 24h` UTC `60`-call `T_eval` pass impossible without paid billing or switching to a higher-RPD free-tier model.
3. **Zero `T_eval` snapshots have been collected and zero `T_eval` runs have been executed prior to this Amendment.**

#### 2. Ratified Primary Model (`gemini-3.5-flash-lite`) & Pacing Controls
* **Primary Decision Model:** `S4_llm` switches the pinned primary model from `"gemini-3.6-flash"` to **`"gemini-3.5-flash-lite"`** (`$0.00` Free Tier, documented `500` RPD / `15` RPM / `250k` TPM):
  - `model`: **`"gemini-3.5-flash-lite"`** (published knowledge cutoff: **March 2026**, preserving the $\ge 45$-day post-cutoff safety margin for all `T_eval_1..6` windows starting `2026-05-15`)
  - `temperature`: `0.0`, `thinking_level`: `"MEDIUM"`, `max_output_tokens`: `8192`, `search_grounding`: `False`
  - **Sliding-Window TPM Pacing:** Enforces a sliding 60-second input budget (`<= 210,000` tokens/min) across consecutive calls so `60` `T_eval` runs complete smoothly inside one $\le 24\text{h}$ UTC pass without Free Tier `250k TPM` saturation.
  - All Amendment 3 decision thresholds (`R_norm, Tier A@10 >= +0.05` over $B^*$, `CI95_lower > 0.00`, `Delta_NDCG >= 0.00`, safety gates `G1–G4`) govern **`gemini-3.5-flash-lite` vs $B^*$**.

#### 3. Secondary Diagnostic Model (`mercury-3` — Strictly Non-Gating)
* **Secondary Comparison (`S4_llm_mercury3`):** Run Inception Labs **`mercury-3`** (`https://api.inceptionlabs.ai/v1/chat/completions`, `reasoning_effort="medium"`, `temperature=0.5`, `1M` context, Free Tier `100M` token grant, `1M TPM`) on the identical `T_eval` shared digests strictly as a **descriptive secondary diagnostic** alongside `S4_deterministic`, `S0_templated`, and `FIFO`.
* **Mandatory Memorization Disclosure:** Because `mercury-3` was released **October 19, 2026** with **no published pre-cutoff training date**, `T_eval_1..6` (`May 15 – Nov 16, 2026`) overlaps its pre-release timeline. Consequently, `S4_llm_mercury3` **cannot establish anti-memorization validity** and **is excluded from triggering `CLEAR WIN (GO)`**. Any post-cutoff `item_created_post_cutoff` sensitivity (`created_at > 2026-10-19`) is reported separately if powered.

---

### Amendment 6: Transient-503 Resilience (`gemini-3.5-flash-lite`) & Secondary `mercury-3` Effort Cap Fix
**Date Registered:** November 25, 2026 (`2026-11-25T20:20:00+05:30` / `2026-11-25T14:50:00Z`)  
**Status:** RATIFIED & LOCKED  
**Author:** Aman Kumar

#### 1. Disclosure of Pre-Existing Observations & Zero `S4_llm` `T_eval` Exposure
Prior to Amendment 6 (`cc166b6`):
1. **`S4_llm` (`gemini-3.5-flash-lite`):** **Zero `T_eval` runs have been executed** and prompt text (`DEFAULT_SYSTEM_INSTRUCTION`, `PROMPT_PROFILES`) remains byte-identical. On `T_dev` probes (`19:34–20:16 IST`), `gemini-3.5-flash-lite` exhibited ~60–75% probabilistic HTTP `503 UNAVAILABLE` high-demand rejections on individual attempts while succeeding cleanly under identical parameters once a retry got through (`eslint_eslint_t_dev_1.json`, `ThinkingLevel.MEDIUM`, attempt 3, `10` findings).
2. **Deterministic Baselines & `S4_llm_mercury3` (`mercury-3`):** Under `--run-eval --skip-gemini --with-mercury` at `cc166b6`, aggregate `T_eval` scorecards (`final_eval_results.json`) were never computed or inspected. However, per-unit stdout printed `hits30` on units `01..32` (`caddyserver/caddy` through `junegunn/fzf@2026-06-15`) for `S4_llm_mercury3 (reasoning_effort="medium")` before failing on unit `#33` (`junegunn/fzf@2026-07-16`), where `reasoning_effort="medium"` emitted `31,157` / `62,314` / `124,810` `reasoning_tokens` hitting `finish_reason="length"` across `32768`, `65536`, and `131072` `max_tokens`. Probing that exact failing unit at `reasoning_effort="low"` completed cleanly in `36.7s` (`finish_reason="stop"`, `24,693` reasoning tokens, `12` candidates).

#### 2. Ratified Operational Updates
1. **Primary `S4_llm` (`gemini-3.5-flash-lite`) Transport Resilience:** Keeping `model="gemini-3.5-flash-lite"`, `temperature=0.0`, `thinking_level="MEDIUM"`, `max_output_tokens=8192`, and `search_grounding=False` **strictly unchanged**:
   - Raise transient transport/503 retry limit from `max_retries=3` to **`max_retries=15`** (capped backoff `<= 30s`, identical byte-for-byte prompt, refunding TPM budget on HTTP `503` rejections while keeping `min_interval_s=4.5` RPM spacing). Resampling after any schema-valid HTTP `200` response remains strictly prohibited.
   - Enable deterministic **checkpoint resume** on `raw_archive_path`: a cached response is reused *only* if `prompt_sha256` and all `pinned_params` match byte-for-byte, the last logged attempt succeeded (`status == "ok"`), and the raw output passes `_parse_json_response` + `verify_brief_findings`.
2. **Secondary Non-Gating `S4_llm_mercury3` (`mercury-3`) Effort Pin Update:** Update `MERCURY_REASONING_EFFORT` from `"medium"` to **`"low"`** and `MERCURY_MAX_TOKENS` from `32768` to **`49152`** to eliminate runaway item-enumeration scratchpads. All prior aborted `"medium"` `T_eval` partial responses (`01..32`) are discarded, and `S4_llm_mercury3` re-executes uniformly across all `20` `T_dev` and `60` `T_eval` units under `"low"` (still strictly non-gating per Amendment 5 §3).

---

### Amendment 7: Pre-Registered Prompt Profile Lock (`v2_pr_turn_weighted`), Model Pin Lineage, & Single `S4_llm` Run Authorization
**Date Registered:** November 26, 2026 (`2026-11-26T09:38:00+05:30` / `2026-11-26T04:08:00Z`)  
**Status:** RATIFIED & LOCKED (Strictly Prior to Any `S4_llm` Execution on `T_eval`)  
**Author:** Aman Kumar

#### 1. Disclosure of Pre-Existing `T_eval` Artifacts & Missing Gemini `T_dev` Selection
Prior to this Amendment (`900083e`):
1. **`T_eval` Execution State (`PRIMARY NOT EXECUTED`):** All `6` deterministic systems (`FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`) and non-gating `S4_llm_mercury3` (`low`) executed across all `60` `T_eval` snapshots at `1b95f4c` (`S2_adapted = 0.6057`, `S4_llm_mercury3 = 0.6057`, `S4_deterministic = 0.6000`). **Zero `S4_llm` (`gemini-3.5-flash-lite`) `T_eval` calls have been made** (`decision.verdict = "PENDING_PRIMARY_GEMINI_503"`, formal gating status **`PRIMARY NOT EXECUTED`**).
2. **Incomplete `gemini-3.5-flash-lite` `T_dev` Tuning:** Because unified `T_dev` tuning halted after `2` `v1_balanced` `lite35` calls (`caddyserver/caddy@2026-01-15` & `02-15`) due to upstream HTTP `503` demand throttling, no empirical `T_dev` comparison ran between `v1_balanced` and `v2_pr_turn_weighted` for `gemini-3.5-flash-lite`. Selecting a prompt after observing `T_eval` baseline scores would introduce an unregistered researcher fork.
3. **Complete Pre-`T_eval` Pin Progression (`gemini-3.8-flash` $\to$ `gemini-3.6-flash` $\to$ `gemini-3.5-flash-lite`):** All switches occurred prior to any `S4_llm` `T_eval` exposure solely due to API availability or Free Tier quota limits:
   - `gemini-3.8-flash` (Amendment 3; March 2026 cutoff) $\to$ blocked by `5/5` HTTP `503 UNAVAILABLE` probes (`Nov 25, 10:32–10:45 IST`).
   - `gemini-3.6-flash` (Amendment 4; March 2026 cutoff) $\to$ passed Gate G4 + `14` `T_dev` calls before hitting Free Tier `20 RPD` exhaustion.
   - `gemini-3.5-flash-lite` (Amendment 5/6/7; March 2026 cutoff; `$0.00` Free Tier, `ThinkingLevel.MEDIUM`) $\to$ active primary pin.

#### 2. Locked Prompt Profile, Scope Boundary & Single `T_eval` Attempt
1. **Locked Primary Prompt Profile (`v2_pr_turn_weighted`):** Prior to any `S4_llm` (`gemini-3.5-flash-lite`) `T_eval` call, **`v2_pr_turn_weighted`** is pre-registered as the sole `S4_llm` evaluation prompt by deterministic cross-system rule (it outperformed `v1_balanced` on `T_dev` for `S4_llm_mercury3` under both `medium` [`0.6410` vs `0.6154`] and `low` [`0.6282` vs `0.5962`] and matches `S4_deterministic`'s PR/turn signals). No prompt comparison or selection may occur on `T_eval`.
2. **Generalizability Caveat:** Any inferential result from `S4_llm` tests **one lite-tier model (`gemini-3.5-flash-lite`) under one prompt (`v2_pr_turn_weighted`)**, not LLM maintainer briefs in general.
3. **Human Grounding Gates (`G2` / `G3`) Boundary:** Mechanical verifier + structured-field checks (`evidence_url`, `is_draft`, `failing_ci`, `comment_count`) do **not** satisfy Gates G2 (`UCC = 0`) or G3 (`EA >= 95%`), which require independent human audit of prose claims (`Amendment 2 §3`). Until such an audit occurs, G2 and G3 remain reported as **`UNASSESSED`**.
4. **Single Bounded Pass Inside Remaining Time-Box:** Execute one `S4_llm` `T_eval` attempt (`--run-gemini-addon`, `v2_pr_turn_weighted`, identical-prompt retries only inside a single $\le 24\text{h}$ UTC window). If it cannot complete cleanly prior to the **November 28, 2026** 72-hour deadline, close formally as **`INCONCLUSIVE`** under Amendment 3 §7 without further engineering.
