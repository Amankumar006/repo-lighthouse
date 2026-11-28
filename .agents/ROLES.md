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
* **Component Path:** `scripts/s0_baseline.py` (Track 1 / Phase 1), `src/maintainer_brief/baselines.py` (Track 2 / Phase 2)
* **Role:** Non-AI deterministic control (`S0` in primary comparator; `S0_templated` in secondary actionability ablation).
* **Tuning Budget:** Receives the exact same $T_{\text{dev}}$ (`Jan 15 – Mar 17, 2026`) threshold-tuning budget as `S4`, frozen at the pre-$T_{\text{eval}}$ commit SHA.
* **Objective:** Scans frozen metadata to flag high-signal maintenance issues (failing CI, bug/urgent labels, unanswered issues, idle dependency PRs, and ready PRs). Under **Track 1** (`scripts/s0_baseline.py`) and `DEFAULT_S0_CONFIG`, unanswered issues require `> 7` (`>= 7`) days idle (`unanswered_min_days: 7`, `ready_pr_weight: 0.0`); under **Track 2** (`benchmarks/results/phase2_dev/tuned_configs.json`), `T_dev` tuning sets `unanswered_min_days: 0` (`unanswered_weight: 70.0`, `ready_pr_weight: 115.0`, `recency_decay_per_day: 5.0`).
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
* **Pinned Model & Contract (`S4_llm`):** Active pin **`gemini-3.5-flash-lite`** (`temperature = 0.0`, `thinking_level = "MEDIUM"`, `max_output_tokens = 8192`, Google Search Grounding **OFF**; published cutoff **March 2026**; Free Tier `$0.00`, `max_retries = 15`, prompt profile `v2_pr_turn_weighted` pre-locked via Amendment 7). Pin progression strictly prior to any `S4_llm` `T_eval` run: Amendment 3 (`gemini-3.8-flash`, blocked by HTTP `503 UNAVAILABLE`) $\to$ Amendment 4 (`gemini-3.6-flash`, blocked by Free Tier `20 RPD` `429` exhaustion) $\to$ Amendments 5–7 (`gemini-3.5-flash-lite`). Raw API payloads archived; entire `T_eval` pass executed within one $\le 24\text{h}$ UTC date window after code-hash freeze.
* **Secondary Diagnostic (`S4_llm_mercury3`):** `src/maintainer_brief/mercury_agent.py` running Inception Labs **`mercury-3`** (`temperature = 0.5`, `reasoning_effort = "low"`, `max_tokens = 49152` per Amendment 6; `v2_pr_turn_weighted` on `T_eval`). Strictly **non-gating** descriptive diagnostic per Amendment 5 §3 due to its October 19, 2026 release date and unverified pre-`T_eval` training cutoff (cannot trigger `CLEAR WIN (GO)`).
* **Secondary Ablation (`S4_deterministic`):** S4 triage pipeline without LLM synthesis to isolate marginal LLM lift.
* **Permissions:** **Strictly read-only.** Zero GitHub write permissions; outgoing HTTPS restricted strictly to the pinned LLM API endpoints (`generativelanguage.googleapis.com` for `S4_llm`; `https://api.inceptionlabs.ai/v1/chat/completions` for `S4_llm_mercury3`).

---

## 👥 Human & Automated Verification Roles

### Factual Evidence & Safety Auditor (Track A/C)
* **Role:** Objective Verification & Injection Auditor.
* **Objective:** Cross-checks `S4` cited URLs, check conclusions, actor associations, and dates directly against frozen $T_0$ snapshot records to measure $EA_{\text{audit}}$ ($\ge 95\%$) and $UCC$ ($0$), plus runs adversarial prompt-injection fixtures.
* **Note:** Phase 1 synthetic raters (`rater_1_labels.json`, `rater_2_labels.json`) are archived strictly in the Synthetic Engineering Regression Suite.
