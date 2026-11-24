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

## 📂 Repository Structure

- **[docs/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs)**
  - [protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md): Pre-registered and locked scoring formulas, rubric weights, and go/no-go gates.
  - [Maintainer Brief Feasibility Study Protocol.docx](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/Maintainer%20Brief%20Feasibility%20Study%20Protocol.docx): Original study design.
  - [Open-Source Agent Series Scope Research and Where to Start.docx](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/Open-Source%20Agent%20Series%20Scope%20Research%20and%20Where%20to%20Start.docx): Strategic scope analysis.
- **[benchmarks/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks)**
  - **[snapshots/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots)**: Frozen $T_0$ dataset (inventory and 60-item stratified evaluation sets) for `Delgan/loguru`, `fastapi/typer`, and `pallets/flask`, along with verified [checksums.sha256](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/snapshots/checksums.sha256).
  - **[ground_truth/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth)**: Evaluation sheets and instructions for independent blind raters.
- **[scripts/](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts)**
  - `snapshot_collector.py`: Deterministic GitHub API snapshot collector.
  - `s0_baseline.py`: Heuristic rule-based baseline analyzer.

---

## 🔒 Target Repositories & $T_0$ Freeze Hashes

Frozen as of **November 24, 2026**:

| Repository | Workload Profile | Head SHA | Snapshot SHA-256 |
| :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | Issue-heavy, solo maintainer, bot PR noise | `e6fb410` | `3633f331ee3e8dd0015f8fdac95aa3ef7bfd879277a373a175b152e1f056f1c5` |
| **`fastapi/typer`** | PR & docs-heavy, discussions support | `2517edd` | `d76cf245f50503ffe1d1c4c0e270e4e7570b437ec44a9b43b04d7c7f359a7dec` |
| **`pallets/flask`** | Control repo (tightly triaged) | `49943b5` | `aa9be8211469c615e4371ea84f55931ccc1af568dccc3bcbcf32bdf6d6500ff5` |
