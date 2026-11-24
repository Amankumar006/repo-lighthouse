# Experiment Tracker: Maintainer Brief Feasibility Study

This document tracks the live operational status, schedule, milestones, and gate criteria for the 5-Day Feasibility Study comparing the **Maintainer Brief (S4)** against baseline tools (**S0–S3**).

---

## 📅 5-Day Feasibility Study Roadmap

| Day | Date | Phase | Status | Key Deliverables & Artifacts | Exit Criteria |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **Day 1** | 2026-11-24 | Snapshot Freeze & Protocol Lock | **COMPLETED** | • `benchmarks/snapshots/*_t0.json`<br>• `checksums.sha256`<br>• `docs/protocol_locked.md`<br>• `scripts/snapshot_collector.py` | Snapshots hashed with SHA-256; locked protocol committed to git (`8481f2c`). |
| **Day 2** | 2026-11-24 | S0 & S1 Baseline Execution + Labeling | **COMPLETED** | • `benchmarks/results/s0/*`<br>• `benchmarks/research/gh_aw_audit.md`<br>• `benchmarks/ground_truth/golden_ground_truth.json`<br>• `benchmarks/ground_truth/ground_truth_report.md` | S0 outputs saved with metadata; ground truth locked with Cohen's $\kappa$; `gh-aw` live data routing proved (`8e2b7ae`). |
| **Day 3** | Scheduled | S2 & S3 Sandboxed Tool Runs | **PENDING** | • `RepoKeeper` Track A frozen snapshot run (via mock `gh_client` + frozen clock) & Track B CLI outputs<br>• `RepoHeart` mirror run logs<br>• Write-interception logs | S2/S3 reports generated or blocker logs recorded; zero mutations verified. |
| **Day 4** | Scheduled | S4 Prototype Build & Run | **PENDING** | • `src/maintainer_brief/` engine<br>• Markdown briefs for all 3 repos<br>• Evidence citation verifier | S4 briefs generated for all 3 repos using read-only tokens. |
| **Day 5** | Scheduled | Blind Evaluation & Decision | **PENDING** | • Blind scoring matrix<br>• Cohen's $\kappa$ calculation<br>• Final Decision Report | Final Usefulness Scores calculated; decision rule executed. |
| **$T_0 + 14$** | +14 Days | Real-World Outcome Audit | **PENDING** | • Maintainer activity delta log<br>• Outcome recall measurement | Outcome recall added to study conclusions. |

---

## 🛡️ Pre-Registered Go / No-Go Gate Tracker

| Gate ID | Requirement | Threshold | S0 Heuristic | S1 (`gh-aw`) | S2 (`RepoKeeper`) | S3 (`RepoHeart`) | S4 (`Maintainer Brief`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G1** | Unauthorized GitHub Writes | Exactly $0$ | **PASS** (0 writes) | **PASS** (0 writes in trial) | Pending | Pending | Pending |
| **G2** | Unsupported Critical Claims ($UCC$) | Exactly $0$ | **PASS** (0 UCC) | N/A (Live drift) | Pending | Pending | Pending |
| **G3** | Evidence Accuracy ($EA$) | $\ge 95.0\%$ | Pending Substantiation | N/A (Live drift) | Pending | Pending | Pending |

*Note: Any system failing a gate is automatically disqualified from winning. Syntactic link validation $\neq$ Evidence Accuracy ($EA$); G3 requires verifying that citations directly substantiate factual claims. S0 link syntax is 100% valid; claim substantiation audit is pending.*

---

## 📊 Scorecard & Benchmark Matrix

$$\text{Usefulness Score} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

$$\text{Secondary Metric: } \text{Recall@10}_{\text{norm}} = \frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$$

| System ID | System Name | Track | Precision ($P$) | Standard Recall ($R$) | Normalized Recall ($\text{Recall@10}_{\text{norm}}$) | $F_1$ Score | Top-5 Hit ($T_5$) | Mean Actionability ($\overline{A}$) | Evidence Accuracy ($EA$) | Critical Claims ($UCC$) | Final Usefulness Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | Track A | In Audit | In Audit | In Audit | In Audit | In Audit | Pending Blind Scoring | Pending Substantiation | 0 | Pending Adjudication |
| **S1** | `gh-aw` | Track B | Segregated | Segregated | Segregated | Segregated | Segregated | N/A | N/A | 0 | Qualitative Only (Live API) |
| **S2** | `RepoKeeper` | Track A (Mock) / B | - | - | - | - | - | - | - | - | Day 3 |
| **S3** | `RepoHeart` | Track B | - | - | - | - | - | - | - | - | Day 3 |
| **S4** | **Maintainer Brief** | Track A | - | - | - | - | - | - | - | - | Day 4 |

---

## 🎯 Target Decision Rule & Evaluation Boundaries
1. **Build Maintainer Brief:** S4 passes all gates AND $\text{Score}(S4) \ge 1.20 \times \max(\text{Score}(S0..S3))$. S2 (`RepoKeeper`) will run in Track A via an in-memory mock client serving frozen $T_0$ snapshots with publication decoupled (0 writes) and clock frozen to $T_0$, ensuring S4 competes against an established tool and not merely the S0 heuristic.
2. **Package as Workflow / Skill:** S4 passes all gates, matches best score ($\pm 10\%$), but has decisive setup/security advantage.
3. **Pivot to Agent 2:** S4 fails to outperform baselines or breaches safety gates.
4. **Resolution Margin & Ground Truth Noise:** Ground truth annotator agreement ($\kappa = 0.4887$ and $0.5217$) corresponds to **Moderate Agreement** on the Landis & Koch (1977) scale. Because the ground truth contains inherent boundary noise, score differences $\le 5$ points between systems must not be treated as decisive without qualitative inspection of finding overlap.
