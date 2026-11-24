# Repo-Lighthouse

**Repo-Lighthouse** is an open-source evaluation and feasibility study repository benchmarking repository-maintenance agents, workflows, and briefs for GitHub.

---

## 🎯 Feasibility Study: Maintainer Brief

This repository hosts the pre-registered 5-day feasibility study comparing an evidence-linked, zero-mutation **Maintainer Brief** (S4) against existing GitHub-native tools:
- **S0:** Rule-based heuristic baseline ([scripts/s0_baseline.py](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/s0_baseline.py))
- **S1:** GitHub Agentic Workflows (`gh-aw`)
- **S2:** `RepoKeeper`
- **S3:** `RepoHeart`
- **S4:** `Maintainer Brief` Prototype

---

## 📑 Core Documentation & Tracking

| Document | Purpose |
| :--- | :--- |
| **[EXPERIMENT_TRACKER.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md)** | Live day-by-day feasibility study roadmap, gate criteria, and scorecard |
| **[CHANGELOG.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/CHANGELOG.md)** | Keep-a-Changelog version history and completed milestone records |
| **[GITLOG.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/GITLOG.md)** | Detailed commit log, semantic conventions, and version history |
| **[CONTRIBUTING.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/CONTRIBUTING.md)** | Developer environment setup, benchmark replication, and safety guidelines |
| **[docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)** | Pre-registered and locked scoring formulas, rubric weights, and go/no-go gates |

---

## 🤖 Agent Governance & File Tracking System

The **[.agents/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents)** directory provides central governance and tracking:
- **[.agents/FILES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/FILES.md):** Complete index of every file in the repository with ownership, purpose, and permissions.
- **[.agents/manifest.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/manifest.json):** Machine-readable tracking manifest containing SHA-256 checksums and access controls.
- **[.agents/ROLES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/ROLES.md):** Formal definitions of all evaluation systems (S0–S4) and evaluator personas.
- **[.agents/SAFETY_RULES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/SAFETY_RULES.md):** Zero-mutation boundaries, prompt-injection defense, and citation enforcement.

---

## 📂 Repository Structure

```text
repo-lighthouse/
├── README.md                          # Project overview and navigation
├── CHANGELOG.md                       # Version and release history
├── GITLOG.md                          # Commit tracking and conventions
├── EXPERIMENT_TRACKER.md              # Live feasibility study tracking
├── CONTRIBUTING.md                    # Setup and development instructions
├── .gitignore                         # Python and environment exclusions
├── .agents/                           # Central agent governance and file registry
│   ├── README.md                      # Overview of the .agents directory
│   ├── FILES.md                       # Comprehensive file tracking index
│   ├── manifest.json                  # Machine-readable file manifest & hashes
│   ├── ROLES.md                       # System & evaluator role definitions
│   └── SAFETY_RULES.md                # Upstream protection & safety boundaries
├── docs/                              # Research documents and locked protocol
│   ├── protocol_locked.md             # Pre-registered locked protocol
│   ├── Maintainer Brief Feasibility Study Protocol.docx
│   └── Open-Source Agent Series Scope Research and Where to Start.docx
├── benchmarks/                        # Benchmark datasets and evaluation results
│   ├── snapshots/                     # Frozen T0 snapshot datasets
│   │   ├── delgan_loguru_t0.json
│   │   ├── fastapi_typer_t0.json
│   │   ├── pallets_flask_t0.json
│   │   ├── checksums.sha256
│   │   └── T0_metadata.json
│   ├── ground_truth/                  # Ground truth evaluation datasets
│   │   ├── rater_template.md          # Blind rater evaluation template
│   │   ├── rater_1_labels.json        # Rater 1 classifications
│   │   ├── rater_2_labels.json        # Rater 2 classifications
│   │   ├── golden_ground_truth.json   # Adjudicated consensus golden dataset
│   │   └── ground_truth_report.md     # Cohen's Kappa reliability report
│   ├── results/                       # System evaluation outputs
│   │   └── s0/                        # S0 heuristic baseline outputs
│   │       ├── delgan_loguru_s0.json
│   │       ├── fastapi_typer_s0.json
│   │       ├── pallets_flask_s0.json
│   │       ├── execution_metadata.json
│   │       └── audit_report.md
│   └── research/                      # Platform and competitor audits
│       └── gh_aw_audit.md             # gh-aw trial mode & logical-repo audit
└── scripts/                           # Tools and evaluators
    ├── snapshot_collector.py          # Deterministic GitHub snapshot collector
    ├── s0_baseline.py                 # Deterministic heuristic baseline analyzer
    └── prepare_ground_truth.py        # Ground truth generation & Cohen's Kappa tool
```

---

## 🔒 Target Repositories & $T_0$ Freeze Hashes

Frozen as of **November 24, 2026**:

| Repository | Workload Profile | Head SHA | Snapshot SHA-256 |
| :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | Issue-heavy, solo maintainer, bot PR noise | `e6fb410` | `3633f331ee3e8dd0015f8fdac95aa3ef7bfd879277a373a175b152e1f056f1c5` |
| **`fastapi/typer`** | PR & docs-heavy, discussions support | `2517edd` | `d76cf245f50503ffe1d1c4c0e270e4e7570b437ec44a9b43b04d7c7f359a7dec` |
| **`pallets/flask`** | Control repo (tightly triaged) | `49943b5` | `aa9be8211469c615e4371ea84f55931ccc1af568dccc3bcbcf32bdf6d6500ff5` |
