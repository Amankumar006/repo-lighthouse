---
name: code-review-quality
description: Reviews code changes, protocol invariants, SHA-256 integrity, and Python test suites strictly within repo-lighthouse. Use when asked to review a diff, check quality, run validation, or confirm a change is safe before committing or pushing.
---

# Code Review & Quality Verification (`repo-lighthouse`)

## Operating Mode
* **Strictly Scoped to `repo-lighthouse`:** Never reference, inspect, or assume external private/client repositories.
* **Read-Only First:** Do not modify locked datasets (`benchmarks/snapshots/*_t0.json`), frozen protocol text (`docs/protocol_locked.md`), or published evaluation tags unless explicitly instructed.

## Validation Checklist
Run and report actual outputs from the repository root:
```bash
pytest tests/ -v
(cd benchmarks/snapshots && shasum -a 256 -c checksums.sha256)
```

Verify `.agents/manifest.json` has `0` SHA-256 mismatches across tracked files, verify `git status` shows no unintended `.env` / credential files, and confirm upstream read-only guards (`ReadOnlyGitHubClient`) remain enforced.
