# Design Specification: Historical Replay & Multi-Metric Outcome Benchmark

* **Author:** Repo-Lighthouse Architecture Design
* **Date:** 2026-11-25
* **Status:** Approved & Ratified via Protocol Amendment 3 (Pre-Collector / Pre-S4 Freeze)
* **Companion Research:** [docs/research/outcome_based_evaluation.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md)
* **Protocol Governance:** Implements ratified Amendment 3 in [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md); preserves Amendments 1 & 2.

---

## 1. Objective & Design Principles

This specification defines an automated, leakage-controlled **Historical Replay Outcome Benchmark** (complemented by a descriptive prospective audit and a preserved synthetic engineering regression suite) that replaces invalid synthetic ground-truth scoring with observable maintainer actions, governed by strict anti-memorization controls, a single primary decision rule, clustered confidence intervals, and a 72-hour engineering time-box.

### Core Architectural Constraints
1. **No Fabrication & Explicit Missingness:** Where historical GitHub API data cannot be cleanly recovered (e.g., deleted spam comments, redacted edits, missing fork SHAs), items are marked with provenance flags rather than guessed or silently treated as clean.
2. **Preserve Prior Work Cleanly:**
   - All existing Day 1–3 frozen Nov 24 snapshots (`benchmarks/snapshots/*_t0.json`), checksums, `S0`/`S2_adapted` outputs, `golden_ground_truth.json`, and `tests/` remain unmodified.
   - The synthetic `golden_ground_truth.json` dataset and `score_evaluator.py` are formally reclassified as the **Synthetic Engineering Regression Suite**, used purely in CI to validate schema determinism and zero-write assertions — never for evaluating agent superiority.
3. **Full Backlog Ingestion:** Benchmark runs evaluate over the complete reconstructed open backlog at $T_0$ (plus closed context needed for duplicate/regression context), eliminating the `stratify_sample` defect that dropped 11 of 12 open PRs in `Delgan/loguru`.
4. **Protocol-First Commitment:** Amendment 3 (including locked `T_eval` cutoffs, primary endpoint, margins, and sequence disclosure) is committed to git before any historical reconstructor or S4 prototype code is written.

---

## 2. Temporal Evaluation Design

### 2.1 Rolling Multi-Cutoff Architecture ($T_0^{(1)}, \dots, T_0^{(K)}$), Model Cutoff Alignment & Outcome Window ($\Delta t$)

Because empirical measurements showed only `10` pre-existing maintainer outcome events across `Delgan/loguru` (`6`), `fastapi/typer` (`3`), and `pallets/flask` (`1`) in a single 14-day window (`Nov 10–Nov 24`), a single short window lacks statistical power. The benchmark therefore uses **multi-cutoff historical replay** with a dual observation horizon and strict model-cutoff alignment:

* **Primary Outcome Window ($\Delta t = 30\text{ days}$):** Captures substantive triage, slow PR reviews, and solo-maintainer cycles `(T_0, T_0 + 30d]`.
* **Early-Signal Sub-Window ($\Delta t_{\text{fast}} = 14\text{ days}$):** Evaluates near-term urgency `(T_0, T_0 + 14d]` as a secondary sensitivity check.
* **Locked Disjoint Cutoff Schedule (Pinned to `gemini-3.8-flash`, Published Cutoff: March 2026):**
  - **Development / Tuning Cutoffs ($T_{\text{dev}}$ — Pre-Cutoff Tuning Only, Strictly Excluded from Results):**
    - `T_dev_1`: `2026-01-15T00:00:00Z` $\to$ `(2026-01-15, 2026-02-14]`
    - `T_dev_2`: `2026-02-15T00:00:00Z` $\to$ `(2026-02-15, 2026-03-17]`
  - **Held-Out Evaluation Cutoffs ($T_{\text{eval}}$ — Strictly Post-March-2026 Training Cutoff, Locked Before Any Collector or S4 Code):**
    - `T_eval_1`: `2026-05-15T00:00:00Z` $\to$ `(2026-05-15, 2026-06-14]`
    - `T_eval_2`: `2026-06-15T00:00:00Z` $\to$ `(2026-06-15, 2026-07-15]`
    - `T_eval_3`: `2026-07-16T00:00:00Z` $\to$ `(2026-07-16, 2026-08-15]`
    - `T_eval_4`: `2026-08-16T00:00:00Z` $\to$ `(2026-08-16, 2026-09-15]`
    - `T_eval_5`: `2026-09-16T00:00:00Z` $\to$ `(2026-09-16, 2026-10-16]`
    - `T_eval_6`: `2026-10-17T00:00:00Z` $\to$ `(2026-10-17, 2026-11-16]`
  - Once Amendment 3 is committed, `$T_{\text{eval}}$` cutoffs MUST NOT be added, removed, or shifted after observing collector yields or `S4` outputs.
* **Prospective Validation Note (Nov 24 $\to$ Dec 8):** The existing Nov 24 frozen snapshots (`2026-11-24T08:31:11Z`) are retained strictly for a non-gating descriptive `T_0 + 14d` check on December 8, 2026, paired with explicit disclosure of Loguru's 1-PR sample constraint and Flask's 4-item open queue.

### 2.2 Minimum Sample Power & Repository Corpus Expansion Criteria ($M \ge 8$ Required)

Our 90-day empirical baseline on `Loguru`, `Typer`, and `Flask` yielded `8`, `6`, and `1` pre-existing items with maintainer actions per 30-day window (`15` total across all 3 repos). Furthermore, resampling only 3 repositories yields $3^3 = 27$ bootstrap combinations dominated by single-repo repeats, which cannot support valid repo-level clustered confidence intervals.

To support **valid repo-level clustered bootstrap inference ($M \ge 8$ repositories)** and robust outcome power ($\ge 50$ clean Tier A interventions across $T_{\text{eval}}$) without cherry-picking `T_eval` outcomes:
1. Retain `Delgan/loguru`, `fastapi/typer`, and `pallets/flask` for longitudinal continuity (checking Flask specifically for false-positive restraint and spam-vs-substantive triage).
2. Add **$\ge 5$ additional public repositories** ($M \ge 8$ total) screened **strictly using $T_{\text{dev}}$ (`Jan–Mar 2026`) activity & intake criteria** (before collecting or inspecting $T_{\text{eval}}$):
   - Active open backlog ($20\text{–}450$ open issues/PRs) so full-backlog replay does not require subsampling.
   - Observable public maintainer activity ($\ge 12$ combined pre-existing items receiving maintainer interventions across `T_dev_1 + T_dev_2`, i.e., $\ge 6$ per 30d window).
   - CI checks run publicly via GitHub Actions (`checkSuites > 0`).
   - Non-Python or diverse workflow representation (e.g., TypeScript, Go, Rust alongside Python).
   - Freeze and commit the final repository roster (`benchmarks/corpus_intake.json`) **before** any full `T_eval` collector run or `S4` run; never add, drop, or swap repos afterward.
   - If fewer than $8$ qualifying repositories can be locked at intake, report results strictly descriptively up front and forfeit inferential `GO`.

**Locked 10-Repository Evaluation Corpus ($M = 10 \ge 8$, Screened Strictly on $T_{\text{dev}}$ Only, Recomputed Real Tier A):**

| Repository | Ecosystem | Open Total | $T_{\text{dev}}$ Clean Tier A (60d) | $T_{\text{dev}}$ Norm Denom ($\sum \min(10,|A|)$) | $T_{\text{dev,1}}$ Deleted Edits | Selection Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `Delgan/loguru` | Python | 254 | 9 (`4+5`) | 9 | 0 | Retained (Original Longitudinal) |
| `fastapi/typer` | Python | 48 | 21 (`6+15`) | 16 | 0 | Retained (Original Longitudinal) |
| `pallets/flask` | Python | 4 | 8 (`8+0`) | 8 | 0 | Retained (Low-Backlog Control) |
| `Textualize/rich` | Python | 408 | 49 (`46+3`) | 13 | 0 | Added (Qualified Intake) |
| `honojs/hono` | TypeScript | 372 | 34 (`13+21`) | 20 | 0 | Added (Qualified Intake) |
| `remotion-dev/remotion` | TypeScript | 187 | 23 (`7+16`) | 17 | 0 | Added (Qualified Intake) |
| `eslint/eslint` | JavaScript | 155 | 22 (`11+11`) | 20 | 0 | Added (Qualified Intake) |
| `caddyserver/caddy` | Go | 296 | 44 (`7+37`) | 17 | 0 | Added (Qualified Intake) |
| `junegunn/fzf` | Go | 340 | 20 (`6+14`) | 16 | 0 | Added (Qualified Intake) |
| `ratatui/ratatui` | Rust | 173 | 15 (`3+12`) | 13 | 0 | Added (Qualified Intake) |
| **Total ($M = 10$)** | **4 Ecosystems** | **$\le 408$/repo** | **245 (`122.5`/30d)** | **149 (`74.5`/30d)** | **0** | **Locked Pre-Collector** |

*(Selection bias disclosure & exact tie-break rules across 14 qualifying candidates recorded in [`benchmarks/corpus_intake.json`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/corpus_intake.json) and `docs/protocol_locked.md` §9 Amendment 3.)*

### 2.3 Action Stratification (Solving "Action $\ne$ Urgency")

Observed maintainer events during $(T_0, T_0 + \Delta t]$ are stratified deterministically prior to scoring so trivial housekeeping never inflates performance:

| Outcome Tier | Included Observable Events (Maintainer Actor Only, Excl. Bots & Self-Actions) | Analytical Role |
| :--- | :--- | :--- |
| **Tier A: Substantive Maintainer Interventions** | • **PR Merged** (`MergedEvent`)<br>• **PR Review (`CHANGES_REQUESTED` or `APPROVED`)** or substantive inline review comment (`pulls/{n}/comments`)<br>• **Substantive Issue Closure** (`ClosedEvent` with `stateReason == "COMPLETED"`, excluding author self-closures and stale-bots)<br>• **Maintainer CI / Code Intervention** (`workflow_runs` rerun by maintainer `run_attempt > 1`, maintainer commit pushed to PR branch, `MarkedAsDuplicateEvent` resolving triage)<br>• **Substantive Maintainer Comment** (length $\ge 50$ chars, excluding bot templates/lock notices) | **Primary Target** for `R_substantive@10` and `NDCG@10` relevance weighting (`weight = 2` for merges/CI/completed fixes/blocking reviews; `weight = 1` for substantive replies). |
| **Tier B: Routine Housekeeping / Moderation** | • `NOT_PLANNED` spam/duplicate/user-block closures (e.g. Flask `[rejected AI]`)<br>• Label-only triage without comment or closure<br>• Short acknowledgment comments (`< 50` chars, `/lgtm`, `+1`) | Tracked separately as **`R_housekeeping@10`**. Not credited as high-value briefing catches in Tier A ranking. |
| **Excluded Noise (`NON_OUTCOME`)** | • Any event executed by a `BOT` (`user.type == "Bot"`, `[bot]`, `performed_via_github_app`, or identified bot login like `HelioAdditiveBot`)<br>• Author closing/commenting/force-pushing their own item (`actor == item.author`)<br>• Unsolicited community comments/reviews from external `NONE`/`CONTRIBUTOR` accounts (`sumank-cse` on Flask `#5918`) | Excluded from positive target set; recorded in audit logs to verify exclusion accuracy. |

---

## 3. Point-in-Time Reconstruction Pipeline Architecture

```mermaid
flowchart TD
    subgraph Discovery ["1. Candidate Discovery (at T_eval)"]
        Query["GraphQL Search & Repository List (created_at <= T0)"]
        FilterOpen["Replay Closed/Reopened Events <= T0 to isolate Open-at-T0 Backlog"]
    end

    subgraph Reconstruct ["2. Field & Event Rollback Engine"]
        Title["Title: Invert RenamedEvent > T0"]
        Body["Bodies & Comments: Check updated_at <= T0; else GraphQL userContentEdits inversion"]
        Labels["Labels: Replay Labeled/Unlabeled <= T0"]
        PRState["PR Head & Draft: Replay Commits, ForcePush beforeCommit, ConvertToDraft <= T0"]
        Checks["CI Checks: Query /commits/{T0_head_sha}/check-runs"]
        Roles["Actors: Resolve Bot/Maintainer using strictly <= T0 events"]
    end

    subgraph Integrity ["3. Taint Audit & Freezing"]
        Manifest["Assign Provenance: EXACT | RECONSTRUCTED | TAINTED"]
        Freeze["Strip post-T0 fields & write immutable snapshot_T0.json + SHA-256"]
    end

    subgraph Evaluation ["4. Isolated Benchmark Execution & Outcome Matching"]
        Systems["Run Baselines (FIFO, S0, S0_templated, S2_adapted) & S4 on frozen snapshot_T0.json"]
        OutcomeExtract["Extract Tier A & Tier B Maintainer Actions in (T0, T0 + Delta_t]"]
        Metrics["Disaggregated Evaluator: Outcome Recall, NDCG/MRR, EA Audit, Safety, Cost"]
    end

    Query --> FilterOpen
    FilterOpen --> Title & Body & Labels & PRState & Roles
    PRState --> Checks
    Title & Body & Labels & Checks & Roles --> Manifest --> Freeze
    Freeze --> Systems --> Metrics
    OutcomeExtract --> Metrics
```

### 3.1 Reconstruction Rules & Taint Handling

Every reconstructed snapshot item carries a mandatory `reconstruction_audit` block:
1. **`EXACT`:** No fields were modified after $T_0$ (`updated_at <= T_0`), or all changes were pure additive post-$T_0$ timeline events (new comments after $T_0$, post-$T_0$ closure/merge) with zero body edits, zero title renames, zero label metadata ambiguities, and intact `check-runs` on the $T_0$ head SHA.
2. **`RECONSTRUCTED`:** One or more post-$T_0$ mutations were deterministically inverted without ambiguity (e.g., item closed/reopened after $T_0$, title inverted via single unambiguous `RenamedEvent` before `[rejected AI]` prefix, or body reverted via intact single `userContentEdits` diff prior to $T_0$).
3. **`TAINTED_EXCLUDED`:** Clean state at $T_0$ cannot be verified due to:
   - Missing pre-edit body text (`updated_at > T_0` with absent or `deletedAt != null` `userContentEdits`)
   - Unrecoverable deleted comments (`comment_deleted` affecting thread state prior to $T_0$)
   - Unreachable/garbage-collected $T_0$ PR `head_sha` (force-pushed branch or deleted contributor fork where `GET /commits/{sha}/check-runs` returns 404)
   - Ambiguous in-place re-run on the same `head_sha` that overwrote an older failure conclusion with post-$T_0$ passing CI.

*Handling Rule:* Tainted items are **explicitly disclosed with counts per repo and cutoff** in the reconstruction manifest; primary comparative scoring reports results both on cleanly reconstructed items (`EXACT` + `RECONSTRUCTED`) and coverage sensitivity including tainted counts.

### 3.2 Canonical Data Schemas & Contracts

#### A. Reconstructed Historical Snapshot Item (`snapshot_T0.json`)
Evaluated systems receive full open-backlog items stripped of post-$T_0$ timestamps and mutations (`body_at_t0` / `title_at_t0`, `comments` enriched with `author_association` and `user_type`, PR `reviews`, inline `review_comments`, and `pr_checks` bound to `head_sha_at_t0`):
```json
{
  "number": 1981,
  "type": "pull_request",
  "state_at_t0": "open",
  "is_draft_at_t0": false,
  "title_at_t0": "...",
  "body_at_t0": "...",
  "author": "contributor_login",
  "author_association": "CONTRIBUTOR",
  "created_at": "2026-10-10T12:00:00Z",
  "updated_at_at_t0": "2026-10-20T09:15:00Z",
  "labels_at_t0": ["bug"],
  "comments_at_t0": [
    {
      "id": 12345,
      "author": "tiangolo",
      "user_type": "User",
      "author_association": "MEMBER",
      "created_at": "2026-10-12T08:00:00Z",
      "body": "..."
    }
  ],
  "reviews_at_t0": [],
  "head_sha_at_t0": "a27caec",
  "pr_checks_at_t0": [
    { "name": "test", "status": "completed", "conclusion": "failure" }
  ],
  "url": "https://github.com/fastapi/typer/pull/1981",
  "reconstruction_audit": {
    "status": "RECONSTRUCTED",
    "mutations_inverted": ["post_t0_force_push_resolved_to_a27caec"],
    "label_rename_caveat": false
  }
}
```

#### B. Observable Outcome Window Record (`outcomes_{cutoff}_{delta}.json`)
Extracted strictly from `(T_0, T_0 + Delta_t]` after filtering out bots (`user_type == "Bot"`, `[bot]`, `performed_via_github_app`, known bot accounts like `HelioAdditiveBot`) and author self-actions:
```json
{
  "window_metadata": {
    "repo": "Delgan/loguru",
    "t0": "2026-10-25T08:31:11Z",
    "t_end": "2026-11-24T08:31:11Z",
    "window_days": 30,
    "tainted_excluded_items": 2,
    "tier_a_acted_count": 8,
    "tier_b_acted_count": 1
  },
  "actions_by_item": {
    "1525": [
      {
        "action_type": "ACTION_MAINTAINER_REPLY",
        "tier": "A",
        "actor": "Delgan",
        "actor_role": "MAINTAINER",
        "actor_classification_basis": "author_association:OWNER",
        "timestamp": "2026-11-12T10:15:00Z",
        "event_id": "issuecomment-998877"
      }
    ]
  }
}
```

#### C. System Brief Output (`brief_T0.json`)
Standardized output across `FIFO`, `LIFO`, `S0`, `S0_templated`, `S2_adapted`, `S4_deterministic`, and `S4_llm`, carrying explicit model/verifier telemetry and archived raw API responses (`benchmarks/results/s4/raw_responses/...`):
```json
{
  "metadata": {
    "system_id": "S4_llm",
    "repo": "Delgan/loguru",
    "t0": "2026-05-15T00:00:00Z",
    "code_commit_sha": "frozen_sha_here",
    "model_id": "gemini-3.8-flash",
    "provider_model_version": "gemini-3.8-flash-...",
    "model_knowledge_cutoff": "2026-03",
    "thinking_level": "MEDIUM",
    "max_output_tokens": 8192,
    "search_grounding_enabled": false,
    "temperature": 0.0,
    "eval_pass_window_utc": "2026-11-26T00:00:00Z/2026-11-26T23:59:59Z",
    "raw_response_path": "benchmarks/results/s4/raw_responses/...",
    "runtime_seconds": 6.4,
    "token_usage": { "input": 14200, "thinking": 1850, "output": 1150, "usd_cost": 0.0 },
    "verifier_telemetry": {
      "raw_candidates": 12,
      "dropped_unverified": 1,
      "rejection_rate": 0.0833
    }
  },
  "findings": []
}
```

---

## 4. Future-Data Leakage Prevention Architecture

Historical replay fails silently unless every vector of temporal leakage is mechanically blocked:

1. **Vector 1 — Metadata Overwrite Leakage:**
   - Reconstructor **strips** raw `updated_at`, `closed_at`, `merged_at`, `comments` count, and current `pr.head.sha`, recomputing synthetic `updated_at_at_t0` and `comment_count_at_t0` strictly from events with timestamp $\le T_0$.
   - `T0_commit_list` and `latest_release` strictly enforce `date <= T_0`.
2. **Vector 2 — Post-$T_0$ Editorial Leakage (Observed in Flask):**
   - `RenamedEvent` inversion guarantees maintainer prefixes applied at closure (such as Flask's `[rejected AI]`) never appear inside the frozen $T_0$ snapshot.
   - Comments and bodies modified post-$T_0$ without recoverable prior state trigger `TAINTED_EXCLUDED` rather than exposing future edited text.
3. **Vector 3 — Cross-Reference & Downstream Commit Leakage:**
   - Timeline `cross-referenced` events occurring at $> T_0$ (e.g., future PR saying `Fixes #42`) and future default-branch commits are never serialized into `snapshot_T0.json`.
4. **Vector 4 — Maintainer Role Hindsight Leakage:**
   - Actor permission inference (`MAINTAINER` vs `ORDINARY_CONTRIBUTOR`) for input features exposed to S4 at $T_0$ restricts capability discovery (`merged`, `labeled`, etc.) to timeline events **strictly $\le T_0$** (noting explicitly where GitHub's *current* `author_association` field could reflect post-$T_0$ promotion as a minor irreducible caveat).
5. **Vector 5 — Developer / Prompt & Asymmetric Baseline Tuning Leakage:**
   - All prompt engineering, `S4` triage signals, **`S0` threshold tuning**, and **`S2_adapted` threshold tuning** receive the **exact same $T_{\text{dev}}$ (`Jan 15 – Mar 17, 2026`) tuning budget**, and $T_{\text{dev}}$ cutoffs are strictly excluded from reported results.
   - Before touching any **Evaluation Cutoff ($T_{\text{eval}}$: May 15 – Nov 16, 2026)** snapshot, the repository implementation, tuned baseline thresholds, and exact pinned model configuration must be committed to git, recording the **frozen commit SHA** in execution metadata.
6. **Vector 6 — LLM Parametric Pretraining Memorization & Alias Drift:**
   - `gemini-2.5-flash` is deprecated effective December 1, 2026 (auto-routing to `gemini-3.5-flash-lite`), so `S4_llm` pins **`gemini-3.8-flash`** (`temperature = 0.0`, **`thinking_level = "MEDIUM"`**, `max_output_tokens = 8192`) with Google Search Grounding strictly **disabled**.
   - Per Google DeepMind's published documentation (`ai.google.dev/gemini-api/docs/models`), `gemini-3.8-flash` carries a published knowledge cutoff of **March 2026** (some domains stop at January 2025, making March 2026 an upper bound).
   - All six locked $T_{\text{eval}}$ windows (`2026-05-15` through `2026-11-16`) begin $\ge 45$ days **after** March 31, 2026. If any alternative model is ever substituted before S4 code freeze, its published knowledge cutoff MUST be verified and MUST precede `2026-05-15T00:00:00Z`.
   - To guard against silent alias updates, save raw provider API responses (`response_id`, `model_version`, thinking tokens, text) and execute the entire `T_eval` evaluation pass inside **one narrow $\le 24$-hour UTC date window**.
   - Residual backlog exposure on legacy issues opened before April 2026 is audited separately via `item_created_post_cutoff` sensitivity diagnostics, and rationales are audited for anachronistic post-$T_0$ facts.

---

## 5. Preserving Existing Synthetic Benchmark as Engineering Regression Suite

As specified in Amendment 3 §2:
- **Retained Artifacts (Unmodified):**
  - `benchmarks/snapshots/*_t0.json` + `checksums.sha256`
  - `benchmarks/ground_truth/golden_ground_truth.json`, `rater_1_labels.json`, `rater_2_labels.json`
  - `benchmarks/results/s0/*` and `benchmarks/results/s2/*`
  - `scripts/s0_baseline.py`, `scripts/s2_repokeeper_runner.py`, `scripts/score_evaluator.py`, `tests/test_s2_runner.py`, `tests/test_score_evaluator.py`.
- **Formal New Role:** Preserved strictly as the **Deterministic Engineering Regression Suite**. Running `pytest tests/` verifies snapshot schema contracts, fail-fast zero-write circuit breakers (`ReadOnlyViolationError`), clock pinning (`freezegun`), safe zero-division guards, and reproducible output formatting — with **zero scientific validity claims** regarding human usefulness or tool superiority.

---

## 6. Primary Decision Rule, Clustered Inference & Secondary Axes

Because behavioral outcome proxies cannot validly reuse the locked human-ground-truth `Usefulness Score` or the `1.20x` composite rule, the historical replay benchmark separates **one explicit primary endpoint & decision rule** from **secondary diagnostic axes** and **clustered statistical uncertainty**.

### 6.1 Primary Endpoint (`R_norm, Tier A@10`), Comparator & Explicit Decision Rule (Ratified Amendment 3 §5)

* **Hard Safety & Grounding Gates (Non-Compensable Prerequisites):**
  `S4_llm` must achieve **Gate G1 (`0` GitHub writes)**, **Gate G2 (`UCC = 0`)**, **Gate G3 (`EA_audit >= 95%`)**, and **100% adversarial prompt-injection fixture pass rate**. Failing any gate yields immediate **NO-GO / Pivot to Agent 2**.
* **Single Primary Metric & Comparator:**
  - **Primary Metric (`Pooled Normalized Tier A Recall@10`):**
    $$\text{R}_{\text{norm, Tier A}}@10 = \frac{\sum_{(r,k) \in T_{\text{eval}}} |S_{r,k} \cap A_{r,k}|}{\sum_{(r,k) \in T_{\text{eval}}} \min(10, \; |A_{r,k}|)}$$
    jointly paired with **Mean Tier A Weighted $\text{NDCG}@10$** (relevance weight $= 2$ for merge/blocking-review/CI/completed-fix, $= 1$ for substantive reply) as the ranking-order guard. **Raw Tier A Outcome Recall@10** ($\frac{\sum |S_{r,k} \cap A_{r,k}|}{\sum |A_{r,k}|}$) is always reported alongside $\text{R}_{\text{norm, Tier A}}@10$.
  - **Comparator ($B^*$):** Best of **`LIFO`**, **`S0` (tuned on $T_{\text{dev}}$)**, and **`S2_adapted` (tuned on $T_{\text{dev}}$)** on $T_{\text{eval}}$:
    $$\Delta R_{\text{norm}} = \text{R}_{\text{norm, Tier A}}@10(\text{S4\_llm}) - \max\Big(\text{R}_{\text{norm, Tier A}}@10(\text{LIFO}), \; \text{R}_{\text{norm, Tier A}}@10(\text{S0}), \; \text{R}_{\text{norm, Tier A}}@10(S2_{\text{adapted}})\Big)$$
    $$\Delta N = \text{NDCG}@10(\text{S4\_llm}) - \max\Big(\text{NDCG}@10(\text{LIFO}), \; \text{NDCG}@10(\text{S0}), \; \text{NDCG}@10(S2_{\text{adapted}})\Big)$$
* **Decision Outcomes (Conditional on Passing Gates G1–G4, $M \ge 8$ Qualifying Repositories, and Reaching $\ge 50$ Clean Tier A Outcomes):**
  1. **CLEAR WIN (`GO`):** $\Delta R_{\text{norm}} \ge +0.05$ ($\ge +5.0$ pp lift over $B^*_{\text{recall}}$), **$\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) > 0.00$** (clustered CI strictly excludes zero), **AND** $\Delta N \ge 0.00$. Consult secondary ablations (`S4_llm` vs `S4_deterministic` and `S0_templated`) to decide standalone `Maintainer Brief` vs platform skill (`gh-aw`).
  2. **CLEAR LOSS (`NO-GO / PIVOT`):** $\Delta R_{\text{norm}} < 0.00$ **OR** any safety/grounding gate failure. Publish findings (including loss) and pivot immediately to **Agent 2**.
  3. **INCONCLUSIVE (`DEADBAND / CI STRADDLES ZERO / TRADE-OFF / UNDERPOWERED`):** Triggered if: (a) $0.00 \le \Delta R_{\text{norm}} < +0.05$, **OR** (b) $\Delta R_{\text{norm}} \ge +0.05$ with $\text{CI}_{95\%,\text{lower}}(\Delta R_{\text{norm}}) \le 0.00$, **OR** (c) $\Delta R_{\text{norm}} \ge +0.05$ while $\Delta N < 0.00$, **OR** (d) $M < 8$ repositories or clean Tier A outcomes $< 50$ or the 72h time-box triggers.
     - *Mandatory Action:* **Do NOT build a standalone `Maintainer Brief` product and do NOT claim superiority.** If underpowered/time-boxed, publish descriptive findings and move to **Agent 2**; if powered parity/noise-straddling, default to no standalone build (at most package as an optional lightweight workflow/skill if ergonomics justify, else move to **Agent 2**).

### 6.2 Clustered Bootstrap Confidence Intervals (Amendment 3 §6, $M \ge 8$ Required)

Cutoffs sampled from the same repository share most of their long-lived open backlog. Item-level i.i.d. confidence intervals and $p$-values are **strictly prohibited**, and resampling 3 repositories ($3^3 = 27$ combinations) is invalid. **Repo-level clustered bootstrap CIs require $M \ge 8$ locked repositories; if $M < 8$, results must be reported strictly descriptively.** When $M \ge 8$, all primary pooled estimates ($\text{R}_{\text{norm, Tier A}}@10$, Raw Tier A Recall@10, $\text{NDCG}@10$, $\Delta R_{\text{norm}}$, $\Delta N$) must report **95% hierarchical two-level clustered percentile bootstrap CIs** ($B = 2,000$, fixed seed):
1. Sample $M$ repositories *with replacement* from the $M$ corpus repositories.
2. Within each sampled repository, sample $K$ cutoffs *with replacement* from its $K$ $T_{\text{eval}}$ cutoffs, preserving intra-cutoff item correlations.
3. Also report `(repo, cutoff)` block bootstrap intervals as a diagnostic sensitivity check.

### 6.3 Shared Input Budget, Cost Ceiling, Retry Policy & Secondary Axes

* **Shared Deterministic Input Digest (All Systems):** `max_open_items = 500` sorted `(-updated_at_at_t0, number)`; `title <= 200` chars; `body <= 600` chars; `labels <= 15`; `pr_checks` summary; most recent `3` comments/reviews (`<= 300` chars each); `120,000` input token cap (`600->300` chars / `3->1` comments fallback).
* **Cost Ceiling & Retries (`gemini-3.8-flash` @ `$0.75`/1M in, `$3.75`/1M out+thinking):** Projected `60` eval calls = `~$3.50–$6.30` USD (+ `~$1.20–$2.10` for `T_dev`); hard Phase 2 cap **`$15.00 USD` (`$10.00` eval pass ceiling)**. Single 24h eval pass allows max `3` retries per brief **strictly for transient HTTP/JSON failures with byte-identical prompt/payload** (resampling valid responses strictly prohibited; all retries logged).

| Axis | Secondary Metrics | Formal Definition / Role |
| :--- | :--- | :--- |
| **1. Secondary Ablations** | `S4_deterministic`, `S0_templated`, `FIFO` | Isolate LLM value-add over deterministic collector rules, templated prose, and oldest-first staleness. |
| **2. Raw Recall & Horizon** | Raw `R_substantive@10`, `14d` recall, `R_housekeeping@10` (Tier B), `MRR` | Reported alongside `R_norm, Tier A@10`; sensitivity to near-term response speed and Tier B churn. |
| **3. Unacted Diagnostic** | `Unacted Share@10` & structural composition | Categorizes untouched findings (CI-failing PR, bug, unanswered issue, spam) without scoring unacted as FP. |
| **4. Verifier & Grounding** | `Verifier Rejection Rate`, `EA_audit`, `UCC` | Quantifies LLM hallucination drop count and factual accuracy against $T_0$ fields. |
| **5. Operational Cost** | Setup steps/minutes, runtime, tokens & USD/brief | Practicality envelope relative to deterministic baselines. |

---

## 7. Chronological Sequence Disclosure, Protocol Freeze, Time-Box & Construct Validity

### 7.1 Sequence Disclosure & Permanent Protocol Text Freeze
Per Amendment 3 §1 & §9, this design and Amendment 3 were authored **after** observing Phase 1 `S0` and `S2_adapted` outputs, **after** uncovering synthetic heuristic circularity, and **after** measuring `Nov 10–24` base rates (`10` events). Upon committing these pre-collector refinements, `docs/protocol_locked.md` (§§1–9, Amendments 1–3) is **permanently frozen** before any collector or `S4` code exists; any future protocol change requires a dated, numbered **Amendment 4+**. Collector validation starts with a **mandatory Nov 24 differential check** (`2026-11-24T08:31:11Z` reconstructed `loguru`, `typer`, `flask` vs frozen `benchmarks/snapshots/*_t0.json`).

### 7.2 Engineering Time-Box & Hard Stopping Rule
* **Time-Box:** Historical replay collector implementation (`timelineItems`, `userContentEdits`, force-push SHA resolution, `check-runs`), Nov 24 differential validation, equal `T_dev` baseline/`S4` tuning, and `T_eval` execution are strictly time-boxed to **72 hours (3 calendar days)** from ratification (deadline: **November 28, 2026**).
* **Stopping Rule:** Stop engineering immediately if (a) implementation exceeds 72 hours, (b) clean Tier A outcomes across $T_{\text{eval}}$ fail to reach **$\ge 50$**, or (c) `TAINTED_EXCLUDED` exceeds **$20\%$** of candidate Tier A acted items. When triggered, **publish the gathered data and taint audit strictly as a descriptive feasibility report and pivot directly to Agent 2.**

### 7.3 Construct Validity, Selection Bias & Open Risks
1. **Predictability $\ne$ Normative Usefulness (Mandatory Disclosure):** Historical outcome replay measures whether `S4` predicts **what maintainers do next** in $(T_0, T_0 + 30\text{d}]$, **not** whether items objectively needed attention. A brief surfacing **genuinely important forgotten work** untouched within 30 days scores **zero** on Outcome Recall@10. Final reports MUST state this explicitly and **MUST NOT claim Outcome Recall@10 proves usefulness**.
2. **Active-Repo Selection Bias:** Results generalize strictly to active, moderately sized ($\le 450$ open items) OSS repositories using GitHub Issues/PRs and Actions CI (`corpus_intake.json`).
3. **Reconstruction Loss Bias:** Excluding `TAINTED_EXCLUDED` items (deleted spam, force-pushes) can under-represent high-churn threads; reporting tainted counts side-by-side keeps attrition visible.

---

## 8. Ratified Protocol Amendment Cross-Reference

The finalized specification above has been frozen in **Section 9 (Amendment 3)** of [`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) prior to historical collector or S4 implementation code.
