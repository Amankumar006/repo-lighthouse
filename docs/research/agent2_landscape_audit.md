# Clean-Room Agent 2 Landscape & Pre-Feasibility Audit

**Date:** 2026-11-26  
**Status:** Exploratory Clean-Room Audit (No Implementation Started)  
**Prerequisite:** Agent 1 (`Maintainer Brief`) ended in formal **`CLEAR LOSS (NO-GO / PIVOT)`** (`0.5429` vs `S2_adapted` `0.6057` and `LIFO` `0.5629` across `60` held-out `T_eval` units). Per Amendment 3 §5 and [`GEMINI.md`](../../GEMINI.md), Agent 2 selection starts strictly clean-room from verified public gaps and fresh fixtures.

---

## 1. Design Filter Derived From Agent 1

`repo-lighthouse` demonstrated three failure modes that invalidate typical "LLM agent wrapper" pitches before code is written:
1. **Heuristic dominance on recency/ranking tasks:** Plain `LIFO` (`0.5629`) outperformed `gemini-3.5-flash-lite` (`0.5429`), and deterministic `S2_adapted` (`0.6057`) tied `mercury-3` (`0.6057`). Any Agent 2 task solvable by sorting, regex, or static rules fails the LLM value-add bar.
2. **Construct-validity & synthetic contamination traps:** Synthetic pilot benchmarks (`kappa ~ 0.50`) and public static benchmarks (`SWE-bench`) overstate performance when held-out point-in-time replay and dumb baselines are absent.
3. **Crowded OSS clone risk:** Checking competitor adoption *before* designing a prototype prevents building the 5th identical wrapper.

---

## 2. Clean-Room Competitor Audit (Nov 2026 Landscape)

| Candidate Track | Verified Existing Open-Source Tools | Saturation / Gap Verdict |
| :--- | :--- | :--- |
| **Personal Knowledge / Local Notes MCP** (Scope Doc Option) | `basic-memory` (`basicmachines-co`, local-first Markdown knowledge graph, 12 tools, leading on Glama registry), `codebase-memory-mcp`, plus thousands of community memory MCP servers | **NO-GO (Saturated):** Local-first Markdown graphs and persistent cross-session recall are already well served. |
| **Everyday Organizers (Receipts, Invoices, ToS/Contracts)** | `open-receipt-ocr`, `receipt-analyzer-llm`, `invoice-extraction-studio`, `Docket`, `Zotriq/invoice-extraction-pipeline`, `ContractGuard`, `AI Law Shield`, `Agreement Analyzer`, `Contract-Clause-Summarizer-Risk-Flagger`, `AI Privacy Policy Analyzer` | **NO-GO (Saturated):** Local OCR/Ollama expense and contract-risk analyzers already have multiple active MIT/OSS CLI, extension, and Docker implementations. |
| **`SKILL.md` Routing & Trigger Evals** | `skillprobe` (`AndreySukhanov/skillprobe`, `Anyesh/skillprobe`), `skillEd`, `aws-samples/sample-agent-skill-eval`, NVIDIA `SkillEvaluator`, Alibaba `skill-up` | **CROWDED on synthetic/trigger tests:** Existing runners focus on `evals.json` trigger collision and LLM-as-a-judge regression, *not* naive heuristic comparators or historical cutoff replay. |
| **MCP Security / DLP Proxies & Preflight Guards** | `philter-mcp`, `redact-mcp`, `mcp-server-conceal`, `@growthspace-engineering/gs-mcp-proxy-pii-redactor`, `mcp-watchdog`, `elliottwaves-20/agent-guard`, `Guarddog-top/mcp-server-guarddog` | **NO-GO (Saturated):** Inline PII/secret scrubbing and preflight GuardDog checks already exist across npm/PyPI/MCP proxies. |
| **PR Guardrails (Test Weakening & Doc Drift)** | `moongci38-oss/testguard`, `Proof of Done`, `slopsieve`, `fiberplane/drift`, `@devinnn/docdrift`, `fireharp/coherence` | **CROWDED:** AST doc anchoring and assertion-weakening CI actions already exist. |
| **Dependency Upgrade Call-Site Bots** | `Blockchain-Oracle/teire`, `daedalus/ImpactGuard`, `BreakGuard`, `DepRepair`, `griffe` (`find_breaking_changes`) | **PARTIALLY COVERED:** Signature diffs (`griffe`) and LLM repair bots (`teire`) exist, but read-only precision audits of *prose-only behavioral* release-note breaks mapped to consumer AST call sites remain thinly evaluated. |

---

## 3. Recommended Clean-Room Agent 2 Shortlist

### Option 1 (Recommended): **Placebo-Baseline & Point-in-Time Feasibility Gate CLI**
Extract and generalize the core methodology proven in `repo-lighthouse` into a domain-agnostic open-source evaluation gate for AI workflows, skills, and MCP tools:
* **Verified Gap:** Existing frameworks (`promptfoo`, `inspect_ai`, `deepeval`, `skillprobe`) snapshot model logs or test `Skill-On` vs `No-Skill` on static fixtures; they do not automatically pit candidate LLM agents against **dumb deterministic baselines** (`LIFO`, frequency, keyword/BM25, regex/AST heuristics) over **point-in-time contamination-free slices** with **clustered bootstrap `GO / INCONCLUSIVE / CLEAR LOSS` kill rules**.
* **Scope:** Lightweight Python CLI + GitHub Action generating standardized baseline vs agent scorecards from frozen point-in-time datasets before developers invest in building production harnesses.
* **Pre-Registered Kill Criterion:** Evaluate across 3–5 public agent/skill benchmark tasks (`M >= 8` clusters where structured); if auto-generated deterministic baselines + point-in-time slicing fail to uncover at least one hidden parity/loss or contamination failure mode missed by default `evals.json`/unit grading within `<= 15` minutes setup, **NO-GO**.

### Option 2 (Technical Sub-Niche Alternative): **Prose-Only Breaking-Change Call-Site Verifier**
If Agent 2 should target everyday developer workflow automation rather than evaluation tooling:
* **Scope:** Read-only analyzer for dependency upgrade PRs that pairs `griffe` / public signature diffs (deterministic baseline) with **prose-only release-note behavioral break extraction** (e.g., altered defaults, quiet behavior/exception shifts not visible in signatures) strictly grounded to consumer AST call sites (`0` hallucinated paths, `0` autonomous edits).
* **Pre-Registered Kill Criterion:** Benchmark on historical open-source major dependency upgrade regressions; compare **Grounded Changelog-to-AST Agent** vs **Pure `griffe`/AST signature diff + keyword grep**. If F1 on behavioral breaks fails to beat deterministic AST + grep by $\ge +10\text{ pp}$ (with `0` invalid file/symbol citations), **NO-GO / PIVOT**.

---

## 4. Immediate Pre-Registration Checklist Before Building Agent 2
1. Pick **Option 1** or **Option 2** (or validate an alternate clean-room non-developer gap with an upfront competitor scan).
2. Freeze held-out public fixtures *before* writing agent prompts or heuristics.
3. Lock the simplest deterministic baseline and a numeric `CLEAR LOSS` kill threshold in a pre-registered `protocol_locked.md` document.
4. Keep Agent 2 strictly in its own clean-room repository or isolated subfolder without referencing external private or outsourced projects.
