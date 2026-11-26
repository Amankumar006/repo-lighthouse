# Workspace Rule: Project Isolation (`repo-lighthouse`)

When operating in this workspace (`repo-lighthouse`), follow these mandatory scope and isolation boundaries:

1. **Workspace-Exclusive Scope:** Operate strictly within `repo-lighthouse` and on greenfield, publicly intended open-source designs. Do not inspect, reference, import, reuse, or base proposals on external private, client, or outsourced repositories or on machine-global rules/skills targeting unrelated projects (even if loaded globally by the host environment).
2. **Clean-Room Agent 2 Research:** Any next-agent evaluation or feasibility study (Agent 2+) must start from verified public problem gaps, greenfield architectures, and fresh public/synthetic evaluation fixtures within this series—never relying on proprietary or third-party client codebases.
3. **Repository Integrity:** Keep frozen snapshot datasets (`benchmarks/snapshots/*_t0.json`), locked protocol specifications (`docs/protocol_locked.md`), tagged evaluation bundles (`benchmarks/results/phase2_eval/`), `.gitignore` secret exclusions, and `.agents/manifest.json` SHA-256 checksums intact and synchronized.
