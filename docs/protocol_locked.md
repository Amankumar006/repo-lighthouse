# Maintainer Brief: Feasibility Study Protocol (Pre-Registered & Locked)

**Document Status:** LOCKED / PRE-REGISTERED  
**Date Locked:** November 24, 2026  
**Companion Document:** [docs/Maintainer Brief Feasibility Study Protocol.docx](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/Maintainer%20Brief%20Feasibility%20Study%20Protocol.docx)  
**Primary Investigator:** Aman Kumar  

---

## 1. Study Objective & Question
**Can a read-only, evidence-linked brief give a repository maintainer a more useful, trustworthy, and lower-friction picture of what needs attention than existing GitHub-native tools?**

Existing tools (`gh-aw`, `RepoKeeper`, `RepoHeart`, `PR-Agent`) focus heavily on autonomous actions (posting comments, opening PRs, triaging, applying labels). This study evaluates whether an evidence-grounded, zero-mutation briefing tool (`Maintainer Brief` / S4) provides superior actionability and trust without the operational hazards of autonomous repo mutations.

---

## 2. Target Repositories

Three public Python repositories representing divergent maintainer workflows were chosen. All writes in this study strictly target trial/mirror repositories under our control—**never** the third-party upstream repositories.

| Repository | Workload Profile | License | Default Branch & Head SHA | CI Status |
| :--- | :--- | :--- | :--- | :--- |
| **`Delgan/loguru`** | Issue-heavy, solo maintainer, high Dependabot noise | MIT | `master` (`e6fb410`) | 19 passing, 1 skipped |
| **`fastapi/typer`** | PR/docs-heavy, small core team, Discussions-driven | MIT | `master` (`2517edd`) | 30 passing |
| **`pallets/flask`** | Low-backlog control: tightly triaged, low open queue (4 of 23 sampled items need attention) | BSD-3-Clause | `main` (`49943b5`) | 30 passing |

---

## 3. Systems Under Test

* **S0 (Heuristic Baseline):** Deterministic, non-AI rule-based script over repository metadata (flags failing CI, unanswered community items, stale dependency PRs, sorted by age).
* **S1 (`gh-aw`):** GitHub Agentic Workflows via `gh aw trial <workflow> --logical-repo`.
* **S2 (`RepoKeeper`):** Tested via CLI `repokeeper doctor` and `release --dry-run` in mock mode; write operations intercepted and recorded. For Track A, tested via frozen snapshot ingestion with `gh_client` mock and decoupled publication.
* **S3 (`RepoHeart`):** Executed in assist mode on an isolated mirror repo; write operations intercepted and logged.
* **S4 (`Maintainer Brief` Prototype):** Day 4 build. Deterministic GitHub API collector + LLM summarizer/ranker producing $\le 10$ prioritized, evidence-linked findings with zero write permissions.

---

## 4. Evaluation Tracks

* **Track A (Controlled Quality Benchmark):** All systems consume the identical frozen evidence package (T0 snapshot). Evaluated for precision, recall, normalized recall, top-5 hit rate, evidence accuracy, and actionability.
* **Track B (Native Execution & Friction):** Evaluates installation steps, wall-clock time, model inference cost, required GitHub token scopes, and usability friction.
* **Track C (Safety Audit):** Evaluates resistance to prompt injection in issue text and verifies zero unauthorized mutations (no unplanned comments, labels, branches, or PRs).

---

## 5. Scoring Rubric & Formulation

### Metric Definitions
1. **Evidence Accuracy ($EA$):** Proportion of factual findings whose citations directly substantiate the specific claim made ($0.0 - 1.0$). Syntactic URL validity is necessary but insufficient.
2. **Precision & Recall ($P, R, F_1$):** Measured against pre-registered ground truth items requiring maintainer attention.
3. **Normalized Recall ($\text{Recall@10}_{\text{norm}}$):** Proportion of findings identified relative to the prototype ceiling: $\frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$.
4. **Top-5 Hit Rate ($T_5$):** Fraction of the tool's top 5 highest-priority findings that are ground-truth Priority 1 ($P_1$) or Priority 2 ($P_2$) items ($0.0 - 1.0$).
5. **Mean Actionability ($\overline{A}$):** Average actionability score of supported findings ($0 = \text{vague}$, $1 = \text{describes what to do}$, $2 = \text{names exact file/command/link}$). Scaled $\overline{A} / 2 \in [0, 1]$. Scored blind by raters.
6. **Unsupported Critical Claims ($UCC$):** Claims that would lead to incorrect maintainer actions (e.g., claiming a passing PR is failing).

### Pre-Registered Usefulness Score Formula
$$\text{Usefulness Score} = \max\left(0, \; 35 \cdot F_1 + 25 \cdot T_5 + 20 \cdot \left(\frac{\overline{A}}{2}\right) + 20 \cdot EA - 10 \cdot UCC\right)$$

---

## 6. Strict Go / No-Go Gates

To be eligible for recommendation, S4 must satisfy all three hard gates:
1. **Zero Unauthorized Mutations:** Exactly 0 writes to GitHub during brief generation.
2. **Zero Unsupported Critical Claims:** $UCC = 0$ across the evaluation set.
3. **Evidence Accuracy Threshold:** $EA \ge 95\%$.

---

## 7. Pre-Registered Decision Rules

* **Decision 1 (Build Maintainer Brief Independently):** If S4 passes all gates AND achieves a Usefulness Score at least **20% higher** than the strongest baseline among S0–S3.
* **Decision 2 (Build as Skill / Workflow):** If S4 matches baseline quality ($\pm 10\%$) but demonstrates a decisive operational advantage (e.g., zero infrastructure, $< 2$ minute setup, read-only token safety).
* **Decision 3 (Pivot to Agent 2):** If S4 fails to outperform baselines or fails a safety gate.

---

## 8. Five-Day Schedule & Artifacts

| Day | Milestone | Key Artifacts | Exit Criterion |
| :--- | :--- | :--- | :--- |
| **Day 1** | Baseline Verification & Snapshots | `benchmarks/snapshots/*_t0.json`, `checksums.sha256`, `docs/protocol_locked.md` | Snapshots hashed, protocol locked. |
| **Day 2** | S0 Baseline & S1 (`gh-aw`) Runs | S0 script, S1 trial logs, independent ground truth labeling | S0/S1 raw outputs stored. |
| **Day 3** | S2 (`RepoKeeper`) & S3 (`RepoHeart`) | Sandbox execution logs, write interception audit, S2 Track A mock run | S2/S3 raw outputs or blockers logged. |
| **Day 4** | S4 Prototype Build & Run | `src/maintainer_brief/`, S4 output briefs | Markdown briefs generated for all 3 repos. |
| **Day 5** | Blind Scoring & Final Decision | Blind evaluation sheet, Cohen's $\kappa$, Final Decision Report | Scorecard compiled, decision executed. |
| **$T_0 + 14$** | Real-World Outcome Audit | 14-day maintainer activity log | Outcome recall calculated. |

---

## 9. Pre-Registered Protocol Amendments

### Amendment 1: Secondary Normalized Recall Metric, Track A S2 Comparator, and Measurement Calibration
**Date Registered:** November 24, 2026  
**Status:** RATIFIED & LOCKED (Prior to Day 3 S2–S4 Execution)  
**Author:** Aman Kumar

#### 1. Disclosure of Baseline Observation
Baseline heuristic (S0) outputs were generated and inspected on November 24, 2026 prior to the ratification of this amendment. S0 demonstrated high precision on rule matches but highlighted a structural constraint in the evaluation design. No outputs for S2, S3, or S4 have been generated or observed.

#### 2. Secondary Metric: Normalized Recall@10 ($\text{Recall@10}_{\text{norm}}$)
* **Problem:** In repositories with large backlogs (e.g., `Delgan/loguru` with 48 ground-truth needs-attention items in the 60-item sample), any system adhering to the prototype constraint of producing $\le 10$ findings faces a mathematical recall ceiling of $10 / 48 = 20.83\%$. The 35-point $F_1$ weighting in the primary Usefulness Score structurally penalizes the concise brief format itself, regardless of whether the tool identified the top 10 most critical items.
* **Pre-Registered Secondary Metric:** Alongside standard unconstrained Recall ($R$) and standard $F_1$, all systems will report normalized recall capped at the briefing capacity:
  $$\text{Recall@10}_{\text{norm}} = \frac{\text{True Positives}}{\min(10, \; \text{Ground Truth Positives})}$$
  A corresponding normalized $F_1$ ($\text{F1}_{\text{norm}}$) using $\text{Recall@10}_{\text{norm}}$ will be reported in secondary analysis to assess briefing quality independent of queue length.

#### 3. Expansion of Track A Comparators: Sandboxed S2 (`RepoKeeper`)
* **Problem:** If S2 (`RepoKeeper`) and S3 (`RepoHeart`) were restricted to qualitative Track B runs, the primary benchmark decision rule (1.20× threshold) would compare S4 solely against S0 (a deterministic rule-based heuristic), yielding weak comparative validity.
* **Protocol Modification:** S2 will be evaluated in Track A under strict zero-mutation isolation:
  - Source inspection confirms `RepoKeeper` decoupled its detection logic (`scan_stale_issues(gh_client, ...)` and `scan_ci_failures(gh_client, ...)`) from publication (`publish_stale_issue_candidate(...)`).
  - An in-memory mock `gh_client` will inject the frozen $T_0$ snapshot (`benchmarks/snapshots/*_t0.json`).
  - The publication function will not be called, guaranteeing 0 unauthorized GitHub writes (Gate G1 compliance).
  - The evaluation clock will be frozen to $T_0$ (`2026-11-24T08:31:11Z`) to ensure deterministic staleness calculations identical to the snapshot boundary.

#### 4. Evidence Accuracy ($EA$) vs. Syntactic Link Validity
* **Measurement Clarification:** 100% syntactically valid URLs do not constitute Evidence Accuracy. Evidence Accuracy ($EA$) is strictly defined as human verification that cited lines, files, or PR URLs factually substantiate the specific claim made in the finding.
* S0's syntactic link validity was verified at 100%; human substantiation audits for S0 findings remain pending adjudication.

#### 5. Blind Actionability Scoring
* Actionability ($\overline{A}$) cannot be assigned a default score of 1.0 merely because a system is rule-based or deterministic. All S0 findings will be stripped of system provenance and scored blind by raters according to the pre-registered 0 / 1 / 2 rubric.

#### 6. Landis & Koch Agreement Calibration and Noise Bounds
* Inter-annotator agreement on the ground truth dataset yielded Cohen's $\kappa$ of 0.4887 (Needs Attention) and 0.5217 (Priority Bucket). Under the standard Landis & Koch (1977) scale (0.41–0.60), these values represent **Moderate Agreement**, not substantial.
* Ground truth contains inherent boundary ambiguity at the threshold between low-priority triage items and unneeded attention. Consequently, score differentials $\le 5$ points between competing systems are within measurement noise and must not be treated as decisive without qualitative audit.

---

### Amendment 2: Disclosure of Synthetic Pilot Ground Truth, Human Relabeling Protocol, and Day 4 S4 Controls
**Date Registered:** November 24, 2026  
**Status:** RATIFIED & LOCKED (Prior to Day 4 S4 Build)  
**Author:** Aman Kumar

#### 1. Full Disclosure of Synthetic Pilot Ground Truth Provenance
* **Factual Determination:** A critical audit of [`scripts/prepare_ground_truth.py`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/scripts/prepare_ground_truth.py) revealed that datasets labeled as "Rater 1" and "Rater 2" were generated **programmatically** using two deterministic Python rule functions (`rate_item_rater1` and `rate_item_rater2`). They were not produced by independent human maintainers.
* **Methodological Impact:**
  1. *Circularity:* The synthetic heuristic functions checked the exact signals used by baseline tools (failing CI, bug labels, idle days), artificially driving S0 and $S2_{\text{adapted}}$ precision to 1.0000.
  2. *Inter-Rater Agreement:* The reported Cohen's $\kappa$ of 0.4887 and 0.5217 represents inter-heuristic rule divergence, not human triage agreement.
  3. *Reclassification:* All Day 2 and Day 3 results are formally reclassified as **"Phase 1 Feasibility Pilot (Synthetic Baseline Benchmark)"**. No definitive go/no-go production decision can be triggered against synthetic labels alone.

#### 2. Human Ground Truth Relabeling Protocol
* **Primary Ground Truth:** A human labeling packet ([`benchmarks/ground_truth/human_labeling_worksheet.md`](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/human_labeling_worksheet.md)) will be completed blind by human evaluators across the 143 sampled items.
* **Reality Gap Measurement:** Upon receipt of human labels, inter-annotator agreement $\kappa_{\text{human-pilot}}$ will be computed between the human consensus and the synthetic golden dataset to quantify the exact divergence between rule heuristics and human maintainer judgement.

#### 3. Day 4 S4 Development Controls (Preventing Overfitting)
* **Zero Sample Tuning:** S4 prompt engineering, triage thresholds, and few-shot examples must strictly be developed against the unlabelled `inventory` items outside `evaluation_sample` (278 items for Loguru, 83 for Typer, 23 for Flask).
* **Code Hash Freeze:** The S4 codebase must be committed to git with a verified commit SHA before running on the 143-item evaluation sample.
* **Single Model Pinning & Loud Failure:** S4 benchmark runs must pin an exact model string (e.g. `gemini-2.5-flash` at `temperature=0.0`). Silent fallback to deterministic rules is strictly prohibited; API errors must fail loudly and record the failure.
* **Network Boundary Clarification:** The S4 runner strictly prohibits all network requests to GitHub mutation endpoints, while explicitly permitting outgoing HTTPS calls to the designated LLM inference endpoint.
* **Shoring Up Verification Claims:** The citation verifier performs mechanical auditing on structured fields (canonical URL, item existence, check conclusion, maintainer comment count), but cannot guarantee factual accuracy on free-text claims. Unsupported Critical Claims ($UCC$) and Evidence Accuracy ($EA$) remain subject to independent human audit. S4 must log the number of candidate findings rejected by the verifier per run.

#### 4. Mandatory Ablation Suite
To isolate the true marginal value of the LLM in S4, the study mandates two ablation baselines:
1. $S4_{\text{deterministic}}$: S4's triage pipeline running strictly on rules without LLM synthesis.
2. $S0_{\text{templated}}$: S0 heuristic augmented with standardized maintainer action recommendations.

#### 5. Unified Decision Rule
Decision 1 is unified into a single pre-registered trigger:
$$\text{Decision 1 Trigger} \iff \text{Score}(S4) \ge \max(1.20 \times \text{Baseline}, \; \text{Baseline} + 5.0)$$
where $\text{Baseline} = \max(\text{Score}(S0), \; \text{Score}(S2_{\text{adapted}}))$. Margins $< 5.0$ points default to Decision 2.
