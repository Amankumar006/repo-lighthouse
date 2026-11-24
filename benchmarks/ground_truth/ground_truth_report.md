# Ground Truth Labeling & Inter-Rater Reliability Report

**Date:** 2026-11-24  
**Protocol Reference:** [docs/protocol_locked.md](file:///Users/amankumar/Aman/Agents/repo-lighthouse/docs/protocol_locked.md) (Locked)  
**Total Evaluated Items:** 143 across 3 repositories  

---

## 📊 Inter-Rater Reliability (Cohen's $\kappa$)

- **Binary Attention Agreement (`needs_attention`):** $\kappa = 0.4887$ (**Moderate Agreement**, Landis & Koch 1977 scale: 0.41–0.60)
- **Categorical Priority Agreement (`P1 / P2 / P3 / none`):** $\kappa = 0.5217$ (**Moderate Agreement**, Landis & Koch 1977 scale: 0.41–0.60)

> [!WARNING] **Methodology Note on Ground Truth Noise & System Scoring:**
> On the standard Landis & Koch (1977) scale, values between 0.41 and 0.60 denote *moderate* agreement; *substantial* agreement starts strictly at $\kappa \ge 0.61$. This moderate agreement indicates non-trivial evaluator subjectivity and noise in the human baseline triage labels. Consequently, small score differences between systems ($\le 5$ points or within standard error margins) cannot be interpreted as decisive evidence of superiority.

Both raters completed independent evaluations isolated from tool outputs and baseline models. Discrepancies were adjudicated into the canonical dataset [golden_ground_truth.json](file:///Users/amankumar/Aman/Agents/repo-lighthouse/benchmarks/ground_truth/golden_ground_truth.json).

---

## 📈 Ground Truth Distribution by Repository

| Repository | Evaluated Items | Needs Attention | Priority 1 (P1) | Priority 2 (P2) | Priority 3 (P3) | No Attention (Closed/Active) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Delgan/loguru`** | 60 | 48 | 5 | 5 | 38 | 12 |
| **`fastapi/typer`** | 60 | 40 | 19 | 21 | 0 | 20 |
| **`pallets/flask`** | 23 | 4 | 0 | 3 | 1 | 19 |
| **Total** | **143** | **92** | **24** | **29** | **39** | **51** |

---

## 🔒 Verification
- The locked scoring protocol in `docs/protocol_locked.md` remains strictly unchanged.
- Frozen $T_0$ datasets in `benchmarks/snapshots/` remain byte-identical.
