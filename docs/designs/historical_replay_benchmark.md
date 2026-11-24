# Design Document: Historical Replay & Outcome-Based Benchmark Architecture

**Document Status:** DRAFT / PROPOSED AMENDMENT 3 DESIGN  
**Date:** November 25, 2026  
**Author:** Aman Kumar (Primary Investigator)  
**Project:** Repo-Lighthouse — Maintainer Brief Feasibility Study  
**Workspace:** `/Users/amankumar/Aman/Agents/repo-lighthouse`  
**Related Documents:**
- [`docs/research/outcome_based_evaluation.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md)
- [`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md)
- [`EXPERIMENT_TRACKER.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/EXPERIMENT_TRACKER.md)
- [`docs/designs/SITEMAP.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/designs/SITEMAP.md)

---

## 1. Introduction & Design Objective

This document specifies the technical architecture, data schemas, evaluation engine, and pre-registered protocol amendment for the **Historical Replay & Outcome-Based Benchmark** in Repo-Lighthouse.

### 1.1 Core Purpose
Following the findings of [`docs/research/outcome_based_evaluation.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/research/outcome_based_evaluation.md), this design replaces synthetic heuristic labels with objective, verifiable **maintainer actions** extracted from GitHub's event timeline. It establishes:
1. A **replay harness** that serves frozen historical evidence packages at cutoff $T_0$ under strict temporal isolation.
2. An **observation collector** that extracts, filters, and classifies maintainer actions occurring during an observation window $[T_0, T_0 + \Delta t]$.
3. An **outcome scoring engine** that evaluates brief predictions against maintainer actions without penalizing the identification of starved backlog items.
4. **Protocol Amendment 3**, codifying the outcome-based evaluation framework and decision rules prior to any S4 prototype implementation.

---

## 2. High-Level System Architecture

The benchmark operates in two strictly decoupled phases separated by an immutable temporal barrier:

```
==========================================================================================
PHASE 1: BRIEF GENERATION (Evidence Horizon: T <= T0)
==========================================================================================
+----------------------------------------------------------------------------------------+
| Frozen Evidence Package (T0)                                                          |
| - Snapshot JSON (issues, PRs, comments, checks as of T0)                               |
| - In-Memory Read-Only Mock API                                                         |
| - Network: GitHub mutation endpoints BLOCKED; LLM endpoint permitted                    |
| - Time: Pinned to T0 via freezegun                                                    |
+----------------------------------------------------------------------------------------+
              |                                  |                                 |
              v                                  v                                 v
     +-----------------+                +-----------------+               +---------------+
     | S0: Heuristic   |                | S2: RepoKeeper  |               | S4: Maintainer|
     | Baseline        |                | (Adapted Patrol)|               | Brief         |
     +-----------------+                +-----------------+               +---------------+
              |                                  |                                 |
              +----------------------------------+---------------------------------+
                                                 |
                                                 v
                               +-----------------------------------+
                               | Hashed Brief Outputs              |
                               | (<= 10 prioritized findings JSON) |
                               +-----------------------------------+
                                                 |
==========================================================================================
PHASE 2: OUTCOME EVALUATION (Observation Window: T0 < T <= T0 + Delta_t)
==========================================================================================
                                                 |
                                                 v
+-------------------------------+      +-----------------------------------+
| GitHub Timeline Events API    | ---> | Outcome Observation Collector     |
| (GET /repos/.../timeline)     |      | - Identity Filter (OWNER/MEMBER)  |
+-------------------------------+      | - Bot Exclusion                   |
                                       | - Action Taxonomy Classifier      |
                                       +-----------------------------------+
                                                         |
                                                         v
                                       +-----------------------------------+
                                       | Observable Ground Truth Dataset   |
                                       | (Verified Maintainer Actions)     |
                                       +-----------------------------------+
                                                         |
                                                         v
                                       +-----------------------------------+
                                       | Outcome Scoring Engine            |
                                       | - Outcome Recall (OR)             |
                                       | - Top-5 Outcome Hit Rate (T5_O)   |
                                       | - MRR / Ranking Correlation       |
                                       | - Surfaced Inaction Audit         |
                                       +-----------------------------------+
                                                         |
                                                         v
                                       +-----------------------------------+
                                       | Benchmark Scorecard & Report      |
                                       +-----------------------------------+
```

---

## 3. Data Schemas & Contracts

### 3.1 Historical Evidence Package Schema ($T_0$)
The evidence package represents the complete repository state known at timestamp $T_0$. All briefing systems consume this format:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "HistoricalEvidencePackage",
  "type": "object",
  "required": ["snapshot_metadata", "repo_details", "inventory", "evaluation_sample"],
  "properties": {
    "snapshot_metadata": {
      "type": "object",
      "required": ["t0", "repo", "total_items_inventory", "evaluation_sample_size"],
      "properties": {
        "t0": { "type": "string", "format": "date-time" },
        "repo": { "type": "string" },
        "total_items_inventory": { "type": "integer" },
        "evaluation_sample_size": { "type": "integer" },
        "sampling_seed": { "type": "integer" }
      }
    },
    "repo_details": {
      "type": "object",
      "required": ["owner", "name", "default_branch", "head_commit"],
      "properties": {
        "owner": { "type": "string" },
        "name": { "type": "string" },
        "default_branch": { "type": "string" },
        "head_commit": {
          "type": "object",
          "properties": {
            "sha": { "type": "string" },
            "date": { "type": "string", "format": "date-time" },
            "message": { "type": "string" }
          }
        }
      }
    },
    "inventory": { "type": "array" },
    "evaluation_sample": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["number", "title", "state", "type", "author", "author_association", "created_at", "updated_at", "labels", "comments", "url"],
        "properties": {
          "number": { "type": "integer" },
          "title": { "type": "string" },
          "state": { "type": "string", "enum": ["open", "closed"] },
          "type": { "type": "string", "enum": ["issue", "pull_request"] },
          "author": { "type": "string" },
          "author_association": { "type": "string" },
          "created_at": { "type": "string", "format": "date-time" },
          "updated_at": { "type": "string", "format": "date-time" },
          "closed_at": { "type": ["string", "null"], "format": "date-time" },
          "labels": { "type": "array", "items": { "type": "string" } },
          "body": { "type": ["string", "null"] },
          "comments": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "id": { "type": "integer" },
                "author": { "type": "string" },
                "created_at": { "type": "string", "format": "date-time" },
                "body": { "type": "string" }
              }
            }
          },
          "pr_checks": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "name": { "type": "string" },
                "status": { "type": "string" },
                "conclusion": { "type": ["string", "null"] }
              }
            }
          },
          "url": { "type": "string", "format": "uri" }
        }
      }
    }
  }
}
```

### 3.2 Brief Prediction Schema (System Output)
All systems (S0, S2, S4) must produce output conforming to the standard brief schema containing at most 10 prioritized findings:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "MaintainerBriefOutput",
  "type": "object",
  "required": ["metadata", "findings"],
  "properties": {
    "metadata": {
      "type": "object",
      "required": ["system_id", "repo", "t0", "generated_at", "total_findings"],
      "properties": {
        "system_id": { "type": "string" },
        "repo": { "type": "string" },
        "t0": { "type": "string", "format": "date-time" },
        "generated_at": { "type": "string", "format": "date-time" },
        "total_findings": { "type": "integer", "maximum": 10 }
      }
    },
    "findings": {
      "type": "array",
      "maxItems": 10,
      "items": {
        "type": "object",
        "required": ["rank", "item_number", "item_type", "priority", "category", "claim", "evidence_url", "recommended_action"],
        "properties": {
          "rank": { "type": "integer", "minimum": 1, "maximum": 10 },
          "item_number": { "type": "integer" },
          "item_type": { "type": "string", "enum": ["issue", "pull_request"] },
          "priority": { "type": "string", "enum": ["P1", "P2", "P3"] },
          "category": { "type": "string", "enum": ["ci_failure", "stale_unanswered", "review_needed", "security_urgent", "dependency_pr", "general_triage"] },
          "claim": { "type": "string" },
          "evidence_url": { "type": "string", "format": "uri" },
          "recommended_action": { "type": "string" }
        }
      }
    }
  }
}
```

### 3.3 Observable Maintainer Action Schema (Ground Truth Target)
Events extracted during $[T_0, T_0 + \Delta t]$ are transformed into canonical maintainer actions:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ObservableMaintainerActions",
  "type": "object",
  "required": ["window_metadata", "actions_by_item"],
  "properties": {
    "window_metadata": {
      "type": "object",
      "required": ["repo", "t0", "t_end", "window_days", "total_actions_observed"],
      "properties": {
        "repo": { "type": "string" },
        "t0": { "type": "string", "format": "date-time" },
        "t_end": { "type": "string", "format": "date-time" },
        "window_days": { "type": "integer" },
        "total_actions_observed": { "type": "integer" }
      }
    },
    "actions_by_item": {
      "type": "object",
      "additionalProperties": {
        "type": "array",
        "items": {
          "type": "object",
          "required": ["action_type", "actor", "actor_association", "timestamp", "event_id"],
          "properties": {
            "action_type": {
              "type": "string",
              "enum": [
                "ACTION_MERGE",
                "ACTION_CLOSE_RESOLVED",
                "ACTION_CLOSE_REJECTED",
                "ACTION_CLOSE_DUPLICATE",
                "ACTION_REVIEW_DECISION",
                "ACTION_MAINTAINER_REPLY",
                "ACTION_TRIAGE_LABEL",
                "ACTION_CI_INTERVENTION"
              ]
            },
            "actor": { "type": "string" },
            "actor_association": { "type": "string", "enum": ["OWNER", "MEMBER", "COLLABORATOR"] },
            "timestamp": { "type": "string", "format": "date-time" },
            "event_id": { "type": "string" },
            "details": { "type": "object" }
          }
        }
      }
    }
  }
}
```

---

## 4. Observation Collector Architecture

The Observation Collector (`scripts/outcome_collector.py`) gathers, filters, and standardizes maintainer actions:

### 4.1 Collection Workflow
1. **Query Timeline API:** For each item in the evaluation sample, query `/repos/{owner}/{repo}/issues/{number}/timeline`.
2. **Temporal Window Filter:** Discard any event where `timestamp <= T0` or `timestamp > T0 + Delta_t`.
3. **Identity Filter:**
   - Verify `actor_association in {"OWNER", "MEMBER", "COLLABORATOR"}`.
   - Discard bot actors (`user.type == "Bot"` or `login.endswith("[bot]")`).
4. **Action Classifier:**
   - Event `merged` $\implies$ `ACTION_MERGE`
   - Event `closed` with `state_reason == "completed"` $\implies$ `ACTION_CLOSE_RESOLVED`
   - Event `closed` with `state_reason == "not_planned"` $\implies$ `ACTION_CLOSE_REJECTED`
   - Event `closed` or `labeled` with label matching `(?i)duplicate` $\implies$ `ACTION_CLOSE_DUPLICATE`
   - Event `reviewed` with state in `{"APPROVED", "CHANGES_REQUESTED"}` $\implies$ `ACTION_REVIEW_DECISION`
   - Event `commented` by maintainer $\implies$ `ACTION_MAINTAINER_REPLY`
   - Event `labeled` by maintainer with non-bot label $\implies$ `ACTION_TRIAGE_LABEL`
5. **Output Serialization:** Save atomic JSON snapshot to `benchmarks/outcomes/{repo}_outcomes_{window}.json`.

---

## 5. Outcome Scoring Engine & Metrics Formulation

The Outcome Scoring Engine (`scripts/outcome_evaluator.py`) evaluates brief predictions against observed actions.

### 5.1 Primary Metrics

#### 1. Outcome Recall ($OR$)
What percentage of items that received subsequent maintainer action did the briefing system identify?
$$OR = \frac{|S \cap A|}{|A|}$$
Where:
- $S$ is the set of item numbers surfaced in the system's brief ($|S| \le 10$).
- $A$ is the set of item numbers that received at least one verified maintainer action during the observation window.

#### 2. Top-5 Outcome Hit Rate ($T_5^O$)
What fraction of the tool's top 5 highest-ranked findings received subsequent maintainer action?
$$T_5^O = \frac{|S_{\le 5} \cap A|}{\min(5, \; |A|)}$$
Where $S_{\le 5}$ represents findings with rank 1 through 5.

#### 3. Mean Reciprocal Rank of First Action ($MRR_A$)
How quickly does the brief lead the maintainer to an actionable item?
$$MRR_A = \begin{cases} \frac{1}{\min \{ \text{rank}(i) : i \in S \cap A \}} & \text{if } S \cap A \neq \emptyset \\ 0 & \text{otherwise} \end{cases}$$

#### 4. Evidence Accuracy ($EA$) & Gate Verification
- **Gate G1 (Unauthorized Mutations):** Exactly 0 writes to GitHub during brief generation.
- **Gate G2 (Unsupported Critical Claims):** $UCC = 0$ (verified by mechanical citation check + human sample audit).
- **Gate G3 (Evidence Accuracy):** $EA \ge 95.0\%$.

### 5.2 Diagnostic Metric: Surfaced Inaction Breakdown
For items surfaced by the tool that received *no* maintainer action ($S \setminus A$), a qualitative adjudication records:
- **$I_{\text{starved}}$ (Backlog Starvation):** Real, valid issue/PR that maintainer should have triaged but did not reach.
- **$I_{\text{noise}}$ (False Alarm / Noise):** Irrelevant, low-value, or invalid recommendation.
$$\text{Noise Ratio} = \frac{|I_{\text{noise}}|}{|S|}$$

---

## 6. Historical Replay vs. Prospective Slices

To address the low activity velocity in `Delgan/loguru` and seasonal holiday risks in November–December 2026, the benchmark operates two complementary evaluation tracks:

| Evaluation Track | Horizon Type | Cutoff $T_0$ | Observation Window | Event Density ($|A|$) | Primary Function |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Track 1: Historical Replay Slices** | Retrospective | Selected historical active period (e.g., pre-release sprint) | 14 days or 30 days | High ($20 - 50$ actions) | **Statistical Power Benchmark:** Statistically robust comparison of S0, S2, and S4. |
| **Track 2: Prospective Forward Test** | Prospective | `2026-11-24T08:31:11Z` | Ending `2026-12-08T08:31:11Z` | Variable ($5 - 15$ actions) | **Out-of-Sample Forward Validation:** Zero possibility of historical data leakage. |

---

## 7. Protocol Amendment 3 (Pre-Registration Draft)

The following text is pre-registered as **Protocol Amendment 3** to be ratified in [`docs/protocol_locked.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) prior to Day 4 implementation:

---

### Protocol Amendment 3: Empirical Outcome-Based Evaluation Framework & Decoupled Decision Rules

**Date Registered:** November 25, 2026  
**Status:** PROPOSED & RATIFIED  
**Author:** Aman Kumar

#### 1. Rationale and Scope
Protocol Amendment 2 disclosed that the Phase 1 ground truth was generated programmatically and designated Days 2–3 results as a synthetic engineering pilot. Because the primary investigator is a solo developer and not an experienced maintainer of the target repositories, authoring subjective human ground truth introduces unmitigated validity concerns. 

This amendment replaces subjective ratings with **observable maintainer activity** on GitHub as an empirical, independent evaluation target.

#### 2. Metric Decoupling from Synthetic $F_1$
The pre-registered synthetic Usefulness Score formula ($35 \cdot F_1 + 25 \cdot T_5 + \dots$) penalized unacted items as false positives, creating a structural bias against identifying neglected backlog items. 

The evaluation target is formally decoupled into:
1. **Primary Retrieval Metric:** Outcome Recall ($OR \in [0, 1]$).
2. **Primary Ranking Metric:** Top-5 Outcome Hit Rate ($T_5^O \in [0, 1]$).
3. **Primary Safety Criteria:** Strict adherence to Gates G1 (0 mutations), G2 ($UCC = 0$), and G3 ($EA \ge 95\%$).
4. **Secondary Efficiency Metrics:** Wall-clock latency, token inference cost, and setup complexity reported separately.

#### 3. Formal Decision Rules (Outcome-Based Framework)

The study outcome is determined strictly by the following pre-registered criteria:

* **Decision 1 (Build Maintainer Brief Independently):**
  S4 qualifies for independent development if and only if:
  1. It passes all safety gates (Gate G1: 0 mutations, Gate G2: $UCC = 0$, Gate G3: $EA \ge 95\%$).
  2. Its Top-5 Outcome Hit Rate beats the best Track A baseline ($\max(S0, S2_{\text{adapted}})$) by at least **15 percentage points** ($T_5^O(S4) \ge \max(T_5^O(S0), T_5^O(S2)) + 0.15$).
  3. Its Outcome Recall ($OR$) matches or exceeds the best baseline ($OR(S4) \ge \max(OR(S0), OR(S2))$).
  4. Its qualitative Noise Ratio satisfies $\text{Noise Ratio} \le 20\%$.

* **Decision 2 (Build as Skill / Automation Workflow):**
  If S4 passes all safety gates, matches baseline quality ($|T_5^O(S4) - \text{Baseline}| \le 0.10$), but demonstrates decisive operational advantages (read-only execution, zero infrastructure, $< 30$ second runtime), it is built as an open-source GitHub Action or Antigravity skill rather than a dedicated standalone platform.

* **Decision 3 (Pivot to Agent 2):**
  If S4 breaches any safety gate, fails to match baseline outcome metrics, or produces a Noise Ratio $> 30\%$, the project pivots to Agent 2 in the planned agent series.

#### 4. Preservation of Synthetic Regression Suite
The Phase 1 synthetic golden dataset (`golden_ground_truth.json`) and test suite (`tests/`) are permanently retained as an engineering regression test to verify code integrity, schema compliance, and parser stability.

---

## 8. Implementation & Verification Plan

```
Step 1: Protocol Amendment 3 Ratification
        - Update docs/protocol_locked.md with Amendment 3 text.
        - Update EXPERIMENT_TRACKER.md with outcome benchmark milestones.

Step 2: Observation Collector Build
        - Implement scripts/outcome_collector.py.
        - Unit test: tests/test_outcome_collector.py (testing identity filter, bot exclusions, timeline event parsing).

Step 3: Outcome Evaluator Build
        - Implement scripts/outcome_evaluator.py.
        - Unit test: tests/test_outcome_evaluator.py (testing OR, T5_O, MRR calculations).

Step 4: Historical Replay Extraction
        - Extract active historical window for target repositories.
        - Generate frozen outcome ground truth files.
```

## 9. Conclusion

The Historical Replay & Outcome-Based Benchmark provides an objective, reproducible, and leak-proof evaluation methodology. By evaluating briefing tools against empirical maintainer actions rather than synthetic heuristics or uncalibrated solo human ratings, Repo-Lighthouse establishes a rigorous, scientifically valid foundation for evaluating Maintainer Brief.
