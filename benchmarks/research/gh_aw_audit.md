# GitHub Agentic Workflows (`gh-aw`) & Repo Assist Feasibility Audit

**Tool Under Test:** GitHub Agentic Workflows (`gh-aw`) v1.2.2  
**Evaluation Track:** Track B (Native Execution & Integration Feasibility)  
**Date:** 2026-11-24  
**Evaluator Account:** `Amankumar006`  
**Upstream Target Tested:** `Delgan/loguru`, `fastapi/typer`, `pallets/flask`  

---

## 1. Executive Summary & Core Research Questions

### Research Question 1: Does `--logical-repo` read frozen $T_0$ fixtures or live upstream data?
**Conclusion: `--logical-repo` reads LIVE upstream GitHub data.**  
Inspection of the compiled workflow AST (`.lock.yml`) confirms that when `--logical-repo <owner/repo>` is supplied:
1. The compiler emits `GH_AW_TARGET_REPO_SLUG: <owner/repo>` into runner environment variables.
2. The agent is explicitly prompted:
   > *"This workflow is running in trial mode. The repository above (<owner/repo>) is the logical target repository. When calling GitHub tools without an explicit owner/repo, use this repository."*
3. The trial runner checks out the target repository's default branch and executes live GitHub API queries (`gh issue list`, `gh api`).
4. **It has no mechanism to accept or replay a static JSON fixture.**

**Consequence for Feasibility Study:**  
Any native run of `gh-aw` will experience live repository drift relative to our frozen $T_0$ snapshot. Therefore, **Track A (Controlled Benchmark on frozen $T_0$) and Track B (Native execution on live repos) must remain strictly segregated**.

---

## 2. Setup & Installation Details

* **CLI Extension:** `github/gh-aw` (installed via `gh extension install github/gh-aw`).
* **Binary Version:** `gh aw version v1.2.2`.
* **Runner Environment:** Requires GitHub Actions runner execution in the cloud.
* **Authentication Scopes:** Requires `repo`, `workflow`, and personal GitHub token. For AI inference, defaults to GitHub Copilot token (`COPILOT_GITHUB_TOKEN`) or organization-centralized token-based inference (`permissions.copilot-requests: write`).

---

## 3. Trial Mode Mechanics & Upstream Protection

`gh aw trial` is designed to isolate testing without mutating upstream repositories:
1. **Host Repository Creation:** `gh aw trial` creates a private host repository in the evaluator's account: `<evaluator_username>/gh-aw-trial` (or a custom `--host-repo`).
2. **Workflow Compilation & Push:** Compiles markdown workflow definitions (e.g., `issue-triage.md`) into self-contained GitHub Actions lock YAML (`.lock.yml`) and pushes to the host repo.
3. **Execution Isolation:** Actions run within the private host repo. Safe-outputs (labels, comments, PRs) are staged or executed only on the host repo unless explicitly allowed.
4. **Upstream Safety:** The upstream target repository (`Delgan/loguru`) is never written to during trial runs, verifying **compliance with Gate 1 (Zero Mutations)**.

---

## 4. Capability Comparison: `issue-triage` vs `repo-assist`

| Dimension | `githubnext/agentics/issue-triage` | `githubnext/agentics/repo-assist` |
| :--- | :--- | :--- |
| **Trigger Model** | Reactive per-item: `issues: [opened, reopened]`, reaction: `eyes` | Scheduled cron (`every 12h`) + slash command (`/repo-assist`) |
| **Context Input** | Single issue context (`${{ github.event.issue.number }}`) | Whole-repository inspection (open issues, PRs, CI, discussions) |
| **Scope of Work** | Classifies issue type, assigns priority labels, finds duplicates, drafts triage note | Triage, fixes bugs, opens draft PRs, dependency updates, CI repair, docs updates |
| **Permissions** | `contents: read`, `issues: read` | Full read access across all repo domains |
| **Safe Outputs** | `add-labels` (max 4), `add-comment` (max 1), `set-issue-type` (max 1) | `create-pull-request`, `add-comment`, `add-labels` |
| **Maintainer Brief Overlap** | Low: operates on one issue at a time, no repo-wide health synthesis | Moderate: inspects repo state, but focuses on autonomous execution rather than concise, evidence-linked briefing |

---

## 5. Identified Blockers & Operational Risks

1. **Remote Execution Dependency:** `gh-aw` cannot execute workflows locally or offline; it requires provisioning cloud repositories and executing GitHub Actions runners.
2. **Model & AIC Billing:** Workflows require AI Credits (AIC) or external model provider keys (Copilot, Claude, Codex, Gemini).
3. **Issue-Triggered Simulation Overhead:** Running `issue-triage` across an entire repository batch requires invoking `gh aw trial` with `--trigger-context <issue URL>` repeatedly for each individual item, incurring high latency and CI consumption.
4. **Snapshot Replay Incompatibility:** Because `gh-aw` does not support offline mock fixtures, it cannot participate directly in Track A without custom mock server harness layers.
