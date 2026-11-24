# Ground Truth Labeling Template & Instructions

**Protocol:** Maintainer Brief Feasibility Study (Track A Quality Benchmark)  
**Evaluator Instructions:**
1. Do **NOT** review any tool outputs before completing this sheet.
2. Label each item in the stratified evaluation sample based solely on repository snapshot data at $T_0$.
3. Fill in each column:
   - **Needs Attention?**: `YES` (maintainer action required) or `NO` (routine/resolved/no action needed).
   - **Reason**: `needs_reply`, `duplicate`, `stale`, `blocked_pr`, `failing_ci`, `docs_drift`, `release_relevant`, or `none`.
   - **Priority**:
     - `P1`: Urgent / High Impact (e.g., security vulnerability, critical regression, broken main build).
     - `P2`: Important (e.g., valid community PR waiting on maintainer review, active bug report).
     - `P3`: Low / Housekeeping (e.g., trivial typo fix, routine dependency bump, stale query).
   - **Notes / Justification**: Brief rationale for the assigned priority and attention flag.

---

## Item Evaluation Table Template

| Repo | Item # | Type | Title | Needs Attention? (Y/N) | Category | Priority (P1/P2/P3) | Rationale / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Delgan/loguru` | #... | Issue | ... | | | | |
| `fastapi/typer` | #... | PR | ... | | | | |
| `pallets/flask` | #... | Issue | ... | | | | |

---

## Inter-Rater Reliability Protocol
* Two raters (Rater 1 and Rater 2) complete independent sheets.
* Cohen's $\kappa$ is computed for `Needs Attention?` (binary) and `Priority` (ordinal).
* Discrepancies are reviewed and resolved in a consensus session, yielding the final **Golden Ground Truth**.
