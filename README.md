# Repo-Lighthouse

**Repo-Lighthouse** is an open-source evaluation and feasibility study repository benchmarking repository-maintenance agents, workflows, and briefs for GitHub.

---

## ⚡ 30-Second TL;DR: Agent 1 Outcome & Series Status

* **Verdict:** **`CLEAR LOSS (NO-GO / PIVOT)`** — Primary `S4_llm` (`0.5429`) lost to plain `LIFO` (`0.5629`) and tuned deterministic `S2_adapted` (`0.6057`, $\Delta R_{\text{norm}} = -0.0629$, 95% CI `[-0.1278, -0.0021]`).
* **Series Status:** **Agent 1 Closed** at `v1.0.1` $\to$ pivoting to clean-room **Agent 2** in [`docs/research/agent2_landscape_audit.md`](docs/research/agent2_landscape_audit.md); Dec 8 descriptive companion check scheduled.
* **Verification:** `34/34` `pytest` passing, `264/264` manifest SHA-256 hashes verified, `G1 & G4 PASS`, `G2 & G3 UNASSESSED`.

| System | `R_norm@10` | `Hits/350` | `NDCG@10` | Role |
| :--- | :---: | :---: | :---: | :--- |
| **`S2_adapted`** | **`0.6057`** | `212/350` | `0.5157` | Tuned comparator ($B^*$) |
| **`S4_llm_mercury3`** | **`0.6057`** | `212/350` | **`0.5199`** | Non-gating secondary LLM (`mercury-3`, `low`) |
| **`S4_deterministic`** | `0.6000` | `210/350` | `0.5145` | 14-feature deterministic ablation |
| **`LIFO`** | `0.5629` | `197/350` | `0.4486` | Plain recency baseline |
| **`S0` / `S0_templated`** | `0.5629` | `197/350` | `0.4666` | Tuned heuristic & prose-template baselines |
| **`S4_llm`** | **`0.5429`** | `190/350` | `0.4999` | Primary decision model (`gemini-3.5-flash-lite`) |
| **`FIFO`** | `0.0629` | `22/350` | `0.0498` | Oldest-item floor |

---

## 🎯 Feasibility Study: Maintainer Brief (Phase 2 — Historical Outcome Replay)

This repository hosts the pre-registered feasibility study comparing an evidence-linked, zero-mutation **Maintainer Brief** (`S4_llm`) against existing baselines (`FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`) and qualitative Track B tools (`gh-aw`, `RepoHeart`).

* **Current Phase:** **Phase 2 Feasibility Study Complete (`CLEAR LOSS (NO-GO / PIVOT)` — Pivot to Agent 2)** — Across $M = 10$ locked repos × `6` held-out `T_eval` cutoffs (`759` clean Tier A outcomes, `1.17%` taint share), primary **`S4_llm` (`gemini-3.5-flash-lite`, `v2_pr_turn_weighted`, `1.6486h` UTC)** scored **`0.5429`** (`190/350`, `NDCG@10 = 0.4999`)—below plain **`LIFO` (`0.5629`)** and underperforming tuned deterministic **`S2_adapted` ($B^* = 0.6057$**, `212/350`, tuned `T_dev = 0.6090`; $\Delta R_{\text{norm}} = -0.0629$, hierarchical CI `[-0.1278, -0.0021]`, block CI `[-0.1066, -0.0176]`). Non-gating `S4_llm_mercury3` tied `S2_adapted` (`0.6057`, `CI95 [-0.0537, +0.0453]`): neither tested LLM beat the best deterministic baseline (`3.8` $\to$ `3.6` $\to$ `3.5-lite`, scoped strictly to lite/single-prompt + Amendment 3 §8 construct-validity boundary). Gates **G1 & G4 PASS**; **G2 & G3 UNASSESSED** (`CLEAR LOSS` does not depend on them). See [`benchmarks/results/phase2_eval/final_feasibility_report.md`](benchmarks/results/phase2_eval/final_feasibility_report.md).
* **Phase 1 Archive:** Day 1–3 synthetic benchmark artifacts (`golden_ground_truth.json`, `S0`, `S2_adapted`, `score_evaluator.py`) are preserved unmodified as the **Synthetic Engineering Regression Suite**.
* **Construct Validity Note:** Historical replay evaluates alignment with observed near-term maintainer actions (predicting what maintainers touch next), **not** normative importance or overall usefulness.

---

## 📑 Core Documentation & Tracking

| Document | Purpose |
| :--- | :--- |
| **[EXPERIMENT_TRACKER.md](EXPERIMENT_TRACKER.md)** | Live study roadmap, gate criteria, Amendment 3 decision matrix, and Phase 1 regression archive |
| **[CHANGELOG.md](CHANGELOG.md)** | Keep-a-Changelog version history and completed milestone records |
| **[GITLOG.md](GITLOG.md)** | Detailed commit log, semantic conventions, and exact SHA history |
| **[CONTRIBUTING.md](CONTRIBUTING.md)** | Developer environment setup, benchmark replication, and safety guidelines |
| **[docs/protocol_locked.md](docs/protocol_locked.md)** | Pre-registered and locked protocol including **Amendments 1–7** |
| **[docs/designs/SITEMAP.md](docs/designs/SITEMAP.md)** | Index of all architecture designs, review reports, and outcome research documents |

---

## 🤖 Agent Governance & File Tracking System

The **[.agents/](.agents)** directory provides central governance and tracking:
- **[.agents/FILES.md](.agents/FILES.md):** Complete index of every tracked file in the repository with ownership, purpose, and permissions.
- **[.agents/manifest.json](.agents/manifest.json):** Machine-readable tracking manifest containing SHA-256 checksums, sizes, and access controls.
- **[.agents/ROLES.md](.agents/ROLES.md):** Formal definitions of all evaluation systems (`S0`–`S4`) and evaluator personas.
- **[.agents/SAFETY_RULES.md](.agents/SAFETY_RULES.md):** Zero-mutation boundaries, prompt-injection defense, and citation enforcement.

---

## 📂 Repository Structure

```text
repo-lighthouse/
├── README.md                          # Project overview and navigation
├── CHANGELOG.md                       # Version and release history
├── GITLOG.md                          # Commit tracking and conventions
├── EXPERIMENT_TRACKER.md              # Live feasibility study tracking & decision rules
├── CONTRIBUTING.md                    # Setup and development instructions
├── GEMINI.md                          # Workspace isolation & clean-room boundary rule
├── LICENSE                            # MIT open-source license
├── .gitignore                         # Python, cache, artifact, and secret exclusions
├── .agents/                           # Central agent governance and file registry
│   ├── README.md                      # Overview of the .agents directory
│   ├── FILES.md                       # Comprehensive file tracking index
│   ├── manifest.json                  # Machine-readable file manifest & hashes
│   ├── ROLES.md                       # System & evaluator role definitions
│   ├── SAFETY_RULES.md                # Upstream protection & safety boundaries
│   └── skills/
│       └── code-review-quality/
│           └── SKILL.md               # Workspace-scoped code, protocol & SHA-256 audit skill
├── docs/                              # Research documents, designs, and locked protocol
│   ├── protocol_locked.md             # Pre-registered locked protocol (Amendments 1–7)
│   ├── Maintainer Brief Feasibility Study Protocol.docx
│   ├── Open-Source Agent Series Scope Research and Where to Start.docx
│   ├── research/
│   │   ├── outcome_based_evaluation.md         # GitHub API empirical reconstruction & cadence study
│   │   └── agent2_landscape_audit.md           # Clean-room Agent 2 competitor scan & shortlist
│   └── designs/                       # Architecture specs, plans, and multi-persona reviews
│       ├── SITEMAP.md
│       ├── historical_replay_benchmark.md      # Approved Amendment 3 benchmark design
│       ├── day_4_maintainer_brief_architecture.md
│       ├── day_3_protocol_amendments_and_s2_sandbox.md
│       ├── day_3_implementation_plan.md
│       └── *_report.md                         # Goldfish swarm review & audit reports
├── benchmarks/                        # Benchmark datasets and evaluation results
│   ├── corpus_intake.json             # Locked 10-repository Phase 2 corpus intake manifest
│   ├── snapshots/                     # Frozen Nov 24 T0 snapshot datasets (SHA-256 locked)
│   ├── ground_truth/                  # Synthetic regression suite & human worksheet
│   ├── replay_dev/                    # Collection manifest & SHA-256 checksums for 20 T_dev runs
│   ├── replay_eval/                   # Collection manifest & SHA-256 checksums for 60 T_eval runs
│   ├── results/                       # System evaluation outputs (s0/, s2/, phase2_dev/, phase2_eval/)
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

---

## 📄 License

Released under the [MIT License](LICENSE).
