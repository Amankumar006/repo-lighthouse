# .agents Directory & File Tracking System

The `.agents/` directory provides centralized tracking, role definitions, permission boundaries, and integrity manifests for autonomous agents, evaluator scripts, and humans working in the **Repo-Lighthouse** workspace.

---

## 📑 Contents

- **[FILES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/FILES.md):** Complete human-readable index of every file in the repository, documenting path, category, description, component owner, and access level.
- **[manifest.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/manifest.json):** Machine-readable tracking manifest containing file metadata, SHA-256 hashes, and agent access controls.
- **[ROLES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/ROLES.md):** Formal definitions of all evaluation agents and personas (S0–S4, Raters).
- **[SAFETY_RULES.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/.agents/SAFETY_RULES.md):** Non-negotiable execution constraints (read-only upstream boundaries, prompt-injection isolation).

---

## 🎯 Purpose of File Tracking

1. **Auditability:** Ensures that no benchmark dataset or protocol definition is mutated without updating the tracked SHA-256 checksums.
2. **Access Control:** Explicitly defines which files agents are allowed to edit (e.g., prototype code in `src/`) versus files that are locked/read-only (e.g., `benchmarks/snapshots/` and `docs/protocol_locked.md`).
3. **Reproducibility:** Allows autonomous agents to automatically inspect repository state, verify checksums, and adhere to project boundaries.
