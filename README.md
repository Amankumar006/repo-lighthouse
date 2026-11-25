# Repo-Lighthouse

**Repo-Lighthouse** is an open-source evaluation and feasibility study repository benchmarking repository-maintenance agents, workflows, and briefs for GitHub.

---

## 🎯 Feasibility Study: Maintainer Brief (Phase 2 — Historical Outcome Replay)

This repository hosts the pre-registered feasibility study comparing an evidence-linked, zero-mutation **Maintainer Brief** (`S4_llm`) against existing baselines (`FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`) and qualitative Track B tools (`gh-aw`, `RepoHeart`).

* **Current Phase:** **Amendment 6 Unified Execution (`gemini-3.5-flash-lite` 503 Resilience + `mercury-3` Low-Effort Pin) Across `20` `T_dev` & `60` `T_eval` Snapshots (`759` Clean Tier A Outcomes, `1.17%` Taint Share)** — Evaluating whether `S4_llm` (`gemini-3.5-flash-lite`, March 2026 cutoff, `temperature=0.0`, `thinking_level="MEDIUM"`, `$0.00` Free Tier, sliding `200k` TPM pacing, `max_retries=15` on transient 503s) outperforms $B^* = \max(\text{LIFO}, \text{S0}, S2_{\text{adapted}})$ (all tuned equally on $T_{\text{dev}}$) across $M=10$ locked repositories ([`benchmarks/corpus_intake.json`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/corpus_intake.json)) on **Pooled Normalized Tier A Recall@10** ($\text{R}_{\text{norm, Tier A}}@10$: $\ge +5$ pp lift, **95% clustered CI lower bound $> 0$**, non-negative **NDCG@10**), governed by a 72-hour time-box ending **November 28, 2026**, alongside secondary non-gating `S4_llm_mercury3` (`reasoning_effort="low"`).
* **Phase 1 Archive:** Day 1–3 synthetic benchmark artifacts (`golden_ground_truth.json`, `S0`, `S2_adapted`, `score_evaluator.py`) are preserved unmodified as the **Synthetic Engineering Regression Suite**.
* **Construct Validity Note:** Historical replay evaluates alignment with observed near-term maintainer actions (predicting what maintainers touch next), **not** normative importance or overall usefulness.

---

## 📑 Core Documentation & Tracking

| Document | Purpose |
| :--- | :--- |
| **[EXPERIMENT_TRACKER.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md)** | Live study roadmap, gate criteria, Amendment 3 decision matrix, and Phase 1 regression archive |
| **[CHANGELOG.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/CHANGELOG.md)** | Keep-a-Changelog version history and completed milestone records |
| **[GITLOG.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/GITLOG.md)** | Detailed commit log, semantic conventions, and exact SHA history |
| **[CONTRIBUTING.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/CONTRIBUTING.md)** | Developer environment setup, benchmark replication, and safety guidelines |
| **[docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)** | Pre-registered and locked protocol including **Amendments 1, 2, and 3** |
| **[docs/designs/SITEMAP.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/SITEMAP.md)** | Index of all architecture designs, review reports, and outcome research documents |

---

## 🤖 Agent Governance & File Tracking System

The **[.agents/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents)** directory provides central governance and tracking:
- **[.agents/FILES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/FILES.md):** Complete index of every tracked file in the repository with ownership, purpose, and permissions.
- **[.agents/manifest.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/manifest.json):** Machine-readable tracking manifest containing SHA-256 checksums, sizes, and access controls.
- **[.agents/ROLES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/ROLES.md):** Formal definitions of all evaluation systems (`S0`–`S4`) and evaluator personas.
- **[.agents/SAFETY_RULES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/SAFETY_RULES.md):** Zero-mutation boundaries, prompt-injection defense, and citation enforcement.

---

## 📂 Repository Structure

```text
repo-lighthouse/
├── README.md                          # Project overview and navigation
├── CHANGELOG.md                       # Version and release history
├── GITLOG.md                          # Commit tracking and conventions
├── EXPERIMENT_TRACKER.md              # Live feasibility study tracking & decision rules
├── CONTRIBUTING.md                    # Setup and development instructions
├── .gitignore                         # Python and environment exclusions
├── .agents/                           # Central agent governance and file registry
│   ├── README.md                      # Overview of the .agents directory
│   ├── FILES.md                       # Comprehensive file tracking index
│   ├── manifest.json                  # Machine-readable file manifest & hashes
│   ├── ROLES.md                       # System & evaluator role definitions
│   └── SAFETY_RULES.md                # Upstream protection & safety boundaries
├── docs/                              # Research documents, designs, and locked protocol
│   ├── protocol_locked.md             # Pre-registered locked protocol (Amendments 1–3)
│   ├── Maintainer Brief Feasibility Study Protocol.docx
│   ├── Open-Source Agent Series Scope Research and Where to Start.docx
│   ├── research/
│   │   └── outcome_based_evaluation.md         # GitHub API empirical reconstruction & cadence study
│   └── designs/                       # Architecture specs, plans, and multi-persona reviews
│       ├── SITEMAP.md
│       ├── historical_replay_benchmark.md      # Approved Amendment 3 benchmark design
│       ├── day_4_maintainer_brief_architecture.md
│       ├── day_3_protocol_amendments_and_s2_sandbox.md
│       ├── day_3_implementation_plan.md
│       └── *_report.md                         # Goldfish swarm review & audit reports
├── benchmarks/                        # Benchmark datasets and evaluation results
│   ├── snapshots/                     # Frozen Nov 24 T0 snapshot datasets (SHA-256 locked)
│   ├── ground_truth/                  # Synthetic regression suite & human worksheet
│   ├── replay_dev/                    # Collection manifest & SHA-256 checksums for 20 T_dev runs
│   ├── replay_eval/                   # Collection manifest & SHA-256 checksums for 60 T_eval runs
│   ├── results/                       # System evaluation outputs (s0/, s2/, phase2_dev/)
│   └── research/                      # Track B audits & Nov 24 differential validation report
├── src/                               # Baseline, historical replay & S4 Maintainer Brief packages
│   ├── replay/                        # Point-in-time reconstructor, digest & clustered metrics
│   ├── maintainer_brief/              # S4_llm, S4_llm_mercury3, S4_det, baselines, verifier & security
│   └── repokeeper/                    # Decoupled S2 patrol detection module
├── scripts/                           # Collectors, runners, and scoring engines
│   ├── snapshot_collector.py          # Nov 24 T0 GitHub snapshot collector
│   ├── historical_collector.py        # Multi-cutoff point-in-time reconstructor CLI
│   ├── run_historical_eval.py         # Phase 2 T_dev tuner, G4 injection audit & T_eval runner
│   ├── s0_baseline.py                 # S0 deterministic heuristic baseline
│   ├── s2_repokeeper_runner.py        # S2_adapted zero-write mock runner
│   ├── prepare_ground_truth.py        # Phase 1 synthetic regression generator
│   └── score_evaluator.py             # Phase 1 regression retrieval/composite scorer
└── tests/                             # Automated engineering regression test suite
    ├── test_historical_collector.py
    ├── test_maintainer_brief.py
    ├── test_s2_runner.py
    └── test_score_evaluator.py
```

---

## 🔒 Target Repositories & Nov 24 $T_0$ Freeze Hashes

Frozen as of **November 24, 2026** (retained for descriptive Dec 8 prospective check & regression suite):

| Repository | Workload Profile | Head SHA | Snapshot SHA-256 |
| :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | Issue-heavy, solo maintainer, bot PR noise | `e6fb410` | `3633f331ee3e8dd0015f8fdac95aa3ef7bfd879277a373a175b152e1f056f1c5` |
| **`fastapi/typer`** | PR & docs-heavy, discussions support | `2517edd` | `d76cf245f50503ffe1d1c4c0e270e4e7570b437ec44a9b43b04d7c7f359a7dec` |
| **`pallets/flask`** | Low-backlog control (4 open items at $T_0$) | `49943b5` | `aa9be8211469c615e4371ea84f55931ccc1af568dccc3bcbcf32bdf6d6500ff5` |
