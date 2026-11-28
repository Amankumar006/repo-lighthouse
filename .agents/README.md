# .agents Directory & File Tracking System

The `.agents/` directory provides centralized tracking, role definitions, permission boundaries, and integrity manifests for autonomous agents, evaluator scripts, and humans working in the **Repo-Lighthouse** workspace.

---

## 📑 Contents

- **[README.md](README.md):** Overview of the `.agents/` registry, file tracking policy, and component index.
- **[FILES.md](FILES.md):** Complete human-readable index of tracked repository files, documenting path, category, description, access level, and directory-level cataloging of the `175` git-tracked raw API response archives.
- **[manifest.json](manifest.json):** Machine-readable tracking manifest containing file metadata, SHA-256 hashes, and agent access controls. By policy, `manifest.json` excludes itself from `"files"` (to avoid a self-hash paradox) while hashing all `264` other git-tracked repository files (`89` core files + `175` raw API response archives).
- **[ROLES.md](ROLES.md):** Formal definitions of all evaluation agents and personas (`S0`–`S4`, `S4_llm_mercury3`, Raters).
- **[SAFETY_RULES.md](SAFETY_RULES.md):** Non-negotiable execution constraints (read-only upstream boundaries, prompt-injection isolation).
- **[skills/code-review-quality/SKILL.md](skills/code-review-quality/SKILL.md):** Workspace-scoped validation skill governing code review, protocol invariants, SHA-256 integrity, and pytest checks strictly within `repo-lighthouse`.

---

## 🎯 Purpose of File Tracking

1. **Auditability:** Ensures that no benchmark dataset or protocol definition is mutated without updating the tracked SHA-256 checksums.
2. **Access Control:** Explicitly defines which files agents are allowed to edit (e.g., prototype code in `src/`) versus files that are locked/read-only (e.g., `benchmarks/snapshots/` and `docs/protocol_locked.md`).
3. **Reproducibility:** Allows autonomous agents to automatically inspect repository state, verify checksums, and adhere to project boundaries.
