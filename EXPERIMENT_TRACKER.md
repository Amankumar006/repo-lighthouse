# Experiment Tracker: Maintainer Brief Feasibility Study

This document tracks the live operational status, schedule, milestones, and gate criteria for the 5-Day Feasibility Study comparing the **Maintainer Brief (S4)** against baseline tools (**S0–S3**).

---

## 📅 5-Day Feasibility Study Roadmap

| Day | Date | Phase | Status | Key Deliverables & Artifacts | Exit Criteria |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **Day 1** | 2026-11-24 | Snapshot Freeze & Protocol Lock | **COMPLETED** | • `benchmarks/snapshots/*_t0.json`<br>• `checksums.sha256`<br>• `docs/protocol_locked.md`<br>• `scripts/snapshot_collector.py` | Snapshots hashed with SHA-256; locked protocol committed to git (`8481f2c`). |
| **Day 2** | 2026-11-24 | S0 & S1 Baseline Execution + Labeling | **COMPLETED** | • `benchmarks/results/s0/*`<br>• `benchmarks/research/gh_aw_audit.md`<br>• `benchmarks/ground_truth/golden_ground_truth.json`<br>• `benchmarks/ground_truth/ground_truth_report.md` | S0 outputs saved with metadata; ground truth locked with Cohen's $\kappa$; `gh-aw` live data routing proved (`8e2b7ae`). |
| **Day 3** | 2026-11-24 | S2 & S3 Sandboxed Tool Runs | **COMPLETED** | • `src/repokeeper/` adapted package<br>• `scripts/s2_repokeeper_runner.py` (Mock client + `freezegun`)<br>• `scripts/score_evaluator.py` dual-metric engine<br>• `benchmarks/results/s2/*`<br>• `benchmarks/research/s2_s3_track_b_audit.md` | S2 results generated across 3 repos; Gate G1 PASS (0 writes); Track B audit logged. |
| **Day 4** | 2026-11-24 | S4 Prototype Build & Run | **PAUSED (Pending Human Labels)** | • S4 Architecture Specification (`day_4_maintainer_brief_architecture.md`)<br>• Human Labeling Worksheet (`human_labeling_worksheet.md`)<br>• Adversarial Injection Fixtures | Coding paused pending human ground truth labeling and S4 control ratification. |
| **Day 5** | Scheduled | Blind Evaluation & Decision | **PENDING** | • Blind scoring matrix<br>• Cohen's $\kappa$ calculation<br>• Final Decision Report | Final Usefulness Scores calculated; decision rule executed. |
| **$T_0 + 14$** | +14 Days | Real-World Outcome Audit | **PENDING** | • Maintainer activity delta log<br>• Outcome recall measurement | Outcome recall added to study conclusions. |

---

## 🛡️ Pre-Registered Go / No-Go Gate Tracker

| Gate ID | Requirement | Threshold | S0 Heuristic | S1 (`gh-aw`) | S2 (`RepoKeeper`) | S3 (`RepoHeart`) | S4 (`Maintainer Brief`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G1** | Unauthorized GitHub Writes | Exactly $0$ | **PASS** (0 writes) | **PASS** (0 writes in trial) | **PASS** (0 writes in $S2_{\text{adapted}}$) | FAIL in Native / Segregated | Pending |
| **G2** | Unsupported Critical Claims ($UCC$) | Exactly $0$ | **PASS** (0 UCC) | N/A (Live drift) | **PASS** (0 UCC) | N/A (Track B) | Pending |
| **G3** | Evidence Accuracy ($EA$) | $\ge 95.0\%$ | Pending Substantiation | N/A (Live drift) | Pending Substantiation | N/A (Track B) | Pending |

*Note: Any system failing a gate is automatically disqualified from winning. Syntactic link validation $\neq$ Evidence Accuracy ($EA$); G3 requires verifying that citations directly substantiate factual claims. S0 and S2 link syntax is 100% valid; claim substantiation audit is pending.*

---

## 📊 Scorecard & Benchmark Matrix

$$\text{Usefulness Score} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

$$\text{Secondary Metric: } \text{Recall@10}_{\text{norm}} = \frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$$

### Per-Repository Quantitative Retrieval Breakdown (Synthetic Pilot Baseline)

| System ID | System Name | Repository | Findings ($N$) | $TP$ | $FP$ | Precision ($P$) | Standard Recall ($R$) | Normalized Recall ($\text{Recall@10}_{\text{norm}}$) | $F_1$ Score | $\text{F1}_{\text{norm}}$ | Top-5 Hit ($T_5$) | Usefulness Score |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | `Delgan/loguru` | 8 | 8 | 0 | 1.0000 | 0.1667 | 0.8000 | 0.2857 | 0.8889 | 1.0000 | Pending Adjudication |
| **S0** | Heuristic Baseline | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 | Pending Adjudication |
| **S0** | Heuristic Baseline | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | Pending Adjudication |
| **S2** | `RepoKeeper` (adapted) | `Delgan/loguru` | 10 | 10 | 0 | 1.0000 | 0.2083 | 1.0000 | 0.3448 | 1.0000 | 0.8000 | Pending Adjudication |
| **S2** | `RepoKeeper` (adapted) | `fastapi/typer` | 10 | 10 | 0 | 1.0000 | 0.2500 | 1.0000 | 0.4000 | 1.0000 | 1.0000 | Pending Adjudication |
| **S2** | `RepoKeeper` (adapted) | `pallets/flask` | 0 | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | Pending Adjudication |

### Summary Macro-Averages (Across All 3 Repositories - Pilot Data)

| System ID | System Name | Track | Mean $P$ | Mean $R$ | Mean $\text{Recall@10}_{\text{norm}}$ | Mean $F_1$ | Mean $\text{F1}_{\text{norm}}$ | Mean $T_5$ | Mean $\overline{A}$ | Evidence Accuracy ($EA$) | Critical Claims ($UCC$) | Final Usefulness Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | Track A | 0.6667 | 0.1389 | 0.6000 | 0.2286 | 0.6296 | 0.6667 | Pending | Pending | 0 | Pending Adjudication |
| **S1** | `gh-aw` | Track B | Segregated | Segregated | Segregated | Segregated | Segregated | Segregated | N/A | N/A | 0 | Qualitative Only (Live API) |
| **S2** | `RepoKeeper` (adapted) | Track A | 0.6667 | 0.1528 | 0.6667 | 0.2483 | 0.6667 | 0.6000 | Pending | Pending | 0 | Pending Adjudication |
| **S3** | `RepoHeart` | Track B | Segregated | Segregated | Segregated | Segregated | Segregated | Segregated | N/A | N/A | >0 | Blocked (Mutation Risk) |
| **S4** | **Maintainer Brief** | Track A | - | - | - | - | - | - | - | - | - | Paused (Pending Human Labels) |

---

## 🎯 Target Decision Rule & Evaluation Boundaries

### Unified Decision 1 Trigger
$$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$

where:
$$\text{Baseline} = \max(\text{Score}(S0), \; \text{Score}(S2_{\text{adapted}}))$$

### Operational Decision Rules:
1. **Decision 1 (Build Maintainer Brief Independently):** S4 passes all safety gates (Gate G1: 0 mutations, Gate G2: $UCC = 0$, Gate G3: $EA \ge 95\%$) AND its Usefulness Score satisfies the unified trigger against the strongest Track A baseline ($\max(S0, S2_{\text{adapted}})$). S3 is Track B and excluded from numeric comparison.
2. **Decision 2 (Package as Workflow / Skill):** S4 passes all gates, matches best score ($\pm 10\%$) or beats baseline by $< 5.0$ points (within human inter-rater noise margin), but demonstrates a decisive setup/security advantage.
3. **Decision 3 (Pivot to Agent 2):** S4 fails to outperform baselines or breaches safety gates.
4. **Resolution Margin & Ground Truth Noise:** Synthetic pilot annotator agreement ($\kappa = 0.4887$ and $0.5217$) measured inter-rule heuristic variance. Definitive production decisions are paused until genuine human labels are collected via [`benchmarks/ground_truth/human_labeling_worksheet.md`](benchmarks/ground_truth/human_labeling_worksheet.md) and $\kappa_{\text{human-pilot}}$ is evaluated.
