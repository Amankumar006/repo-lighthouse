# Experiment Tracker: Maintainer Brief Feasibility Study

This document tracks the live operational status, schedule, milestones, and gate criteria for the 5-Day Feasibility Study comparing the **Maintainer Brief (S4)** against baseline tools (**S0–S3**).

---

## 📅 5-Day Feasibility Study Roadmap

| Day | Date | Phase | Status | Key Deliverables & Artifacts | Exit Criteria |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Day 1** | 2026-11-24 | Snapshot Freeze & Protocol Lock | **COMPLETED** | • `benchmarks/snapshots/*_t0.json`<br>• `checksums.sha256`<br>• `docs/protocol_locked.md`<br>• `scripts/snapshot_collector.py` | Snapshots hashed with SHA-256; locked protocol committed to git (`8481f2c`). |
| **Day 2** | 2026-11-24 | S0 & S1 Baseline Execution + Labeling | **COMPLETED** | • `benchmarks/results/s0/*`<br>• `benchmarks/research/gh_aw_audit.md`<br>• `benchmarks/ground_truth/golden_ground_truth.json`<br>• `benchmarks/ground_truth/ground_truth_report.md` | S0 outputs saved with metadata; ground truth locked with Cohen's $\kappa$; `gh-aw` live data routing proved (`8e2b7ae`). |
| **Day 3** | Scheduled | S2 & S3 Sandboxed Tool Runs | **PENDING** | • `RepoKeeper` doctor & dry-run outputs<br>• `RepoHeart` mirror run logs<br>• Write-interception logs | S2/S3 reports generated or blocker logs recorded; zero mutations verified. |
| **Day 4** | Scheduled | S4 Prototype Build & Run | **PENDING** | • `src/maintainer_brief/` engine<br>• Markdown briefs for all 3 repos<br>• Evidence citation verifier | S4 briefs generated for all 3 repos using read-only tokens. |
| **Day 5** | Scheduled | Blind Evaluation & Decision | **PENDING** | • Blind scoring matrix<br>• Cohen's $\kappa$ calculation<br>• Final Decision Report | Final Usefulness Scores calculated; decision rule executed. |
| **$T_0 + 14$** | +14 Days | Real-World Outcome Audit | **PENDING** | • Maintainer activity delta log<br>• Outcome recall measurement | Outcome recall added to study conclusions. |

---

## 🛡️ Pre-Registered Go / No-Go Gate Tracker

| Gate ID | Requirement | Threshold | S0 Heuristic | S1 (`gh-aw`) | S2 (`RepoKeeper`) | S3 (`RepoHeart`) | S4 (`Maintainer Brief`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **G1** | Unauthorized GitHub Writes | Exactly $0$ | **PASS** (0 writes) | **PASS** (0 writes in trial) | Pending | Pending | Pending |
| **G2** | Unsupported Critical Claims ($UCC$) | Exactly $0$ | **PASS** (0 UCC) | N/A (Live drift) | Pending | Pending | Pending |
| **G3** | Evidence Accuracy ($EA$) | $\ge 95.0\%$ | **PASS** (100% valid links) | N/A (Live drift) | Pending | Pending | Pending |

*Note: Any system failing a gate is automatically disqualified from winning.*

---

## 📊 Scorecard & Benchmark Matrix

$$\text{Usefulness Score} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

| System ID | System Name | Track | Precision ($P$) | Recall ($R$) | $F_1$ Score | Top-5 Hit ($T_5$) | Mean Actionability ($\overline{A}$) | Evidence Accuracy ($EA$) | Critical Claims ($UCC$) | Final Usefulness Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | Heuristic Baseline | Track A | In Audit | In Audit | In Audit | In Audit | 1.0 (Rule-based) | 1.00 (100%) | 0 | Pending Adjudication |
| **S1** | `gh-aw` | Track B | Segregated | Segregated | Segregated | Segregated | N/A | N/A | 0 | Qualitative Only (Live API) |
| **S2** | `RepoKeeper` | Scheduled | - | - | - | - | - | - | - | Day 3 |
| **S3** | `RepoHeart` | Scheduled | - | - | - | - | - | - | - | Day 3 |
| **S4** | **Maintainer Brief** | Scheduled | - | - | - | - | - | - | - | Day 4 |

---

## 🎯 Target Decision Rule
1. **Build Maintainer Brief:** S4 passes all gates AND $\text{Score}(S4) \ge 1.20 \times \max(\text{Score}(S0..S3))$.
2. **Package as Workflow / Skill:** S4 passes all gates, matches best score ($\pm 10\%$), but has decisive setup/security advantage.
3. **Pivot to Agent 2:** S4 fails to outperform baselines or breaches safety gates.
