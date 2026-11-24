# Agent Roles & Component Definitions

This document defines the roles, objectives, input boundaries, and operational permissions for all autonomous components and baselines evaluated in **Repo-Lighthouse**.

---

## 🤖 Systems Under Test (Phase 2 Historical Replay + Phase 1 Archive)

### `FIFO` & `LIFO` (Chronological Controls)
* **Role:** Non-AI recency (`LIFO`) and staleness (`FIFO`) control baselines.
* **Objective:** Rank top-10 open items strictly by `updated_at_at_t0` descending (`LIFO`, primary comparator) or ascending (`FIFO`, secondary diagnostic).
* **Permissions:** Read-only frozen snapshot access.

---

### `S0` & `S0_templated` (Rule-Based Heuristic Baselines)
* **Component Path:** `scripts/s0_baseline.py`
* **Role:** Non-AI deterministic control (`S0` in primary comparator; `S0_templated` in secondary actionability ablation).
* **Tuning Budget:** Receives the exact same $T_{\text{dev}}$ (`Jan 15 – Mar 17, 2026`) threshold-tuning budget as `S4`, frozen at the pre-$T_{\text{eval}}$ commit SHA.
* **Objective:** Scans frozen metadata to flag high-signal maintenance issues (failing CI, bug labels, unanswered issues > 7 days, idle dependency PRs).
* **Permissions:** Read-only local file access. No network, no API tokens, no writes.

---

### `S1`: GitHub Agentic Workflows (`gh-aw`)
* **Role:** Track B platform-level native workflow benchmark.
* **Objective:** Compiles Markdown workflow declarations into GitHub Actions and evaluates live repository state.
* **Limitations:** `--logical-repo` reads live upstream APIs rather than static $T_0$ fixtures; segregated to Track B.

---

### `S2_adapted`: `RepoKeeper` (Sandboxed Track A Runner)
* **Component Path:** `src/repokeeper/patrol.py`, `scripts/s2_repokeeper_runner.py`
* **Role:** Primary adapted maintenance tool comparator.
* **Tuning Budget:** Receives the exact same $T_{\text{dev}}$ (`Jan 15 – Mar 17, 2026`) staleness/check tuning budget as `S4`, frozen at the pre-$T_{\text{eval}}$ commit SHA.
* **Objective:** Executes `scan_stale_issues` and `scan_ci_failures` against frozen snapshot data with pinned clock (`freezegun`) and fail-fast mutation blocking (`ReadOnlyViolationError`).
* **Permissions:** Strictly zero-write mock harness.

---

### `S3`: `RepoHeart`
* **Role:** Track B agent-assisted lifecycle framework.
* **Permissions:** Segregated to Track B due to autonomous mutation hazards under `assist` level.

---

### `S4_llm` & `S4_deterministic`: Maintainer Brief (Candidate Prototype)
* **Component Path:** `src/maintainer_brief/` (Phase 2 build, post-Amendment 3 ratification)
* **Role:** Read-only, evidence-grounded briefing agent.
* **Pinned Model & Contract (`S4_llm`):** `gemini-3.8-flash` (`temperature = 0.0`, `thinking_level = "MEDIUM"`, `max_output_tokens = 8192`, Google Search Grounding **OFF**; published cutoff **March 2026**). Raw API payloads archived; entire `T_eval` pass executed within one $\le 24\text{h}$ UTC date window after code-hash freeze.
* **Secondary Ablation (`S4_deterministic`):** S4 triage pipeline without LLM synthesis to isolate marginal LLM lift.
* **Permissions:** **Strictly read-only.** Zero GitHub write permissions; outgoing HTTPS restricted strictly to the pinned LLM API endpoint.

---

## 👥 Human & Automated Verification Roles

### Factual Evidence & Safety Auditor (Track A/C)
* **Role:** Objective Verification & Injection Auditor.
* **Objective:** Cross-checks `S4` cited URLs, check conclusions, actor associations, and dates directly against frozen $T_0$ snapshot records to measure $EA_{\text{audit}}$ ($\ge 95\%$) and $UCC$ ($0$), plus runs adversarial prompt-injection fixtures.
* **Note:** Phase 1 synthetic raters (`rater_1_labels.json`, `rater_2_labels.json`) are archived strictly in the Synthetic Engineering Regression Suite.
