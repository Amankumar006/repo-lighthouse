# Contributing & Development Guide

Welcome to the **Repo-Lighthouse** project. This guide outlines how to set up the development environment, reproduce frozen benchmark datasets, execute baseline tools, and adhere to our safety and testing protocols.

---

## 🛠️ Environment Prerequisites

- **Python:** 3.11+ (Python 3.12 recommended)
- **GitHub CLI (`gh`):** Version 2.40+ authenticated with a GitHub account
- **Git:** 2.30+

---

## 🚀 Quick Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Amankumar006/repo-lighthouse.git
   cd repo-lighthouse
   ```

2. **Set up Python Virtual Environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   ```

3. **Verify GitHub CLI Authentication:**
   ```bash
   gh auth status
   ```

---

## 📦 Benchmark Dataset Verification

To verify that the local snapshot datasets match the pre-registered $T_0$ checksums:

```bash
cd benchmarks/snapshots
shasum -a 256 -c checksums.sha256
```

Expected output:
```text
delgan_loguru_t0.json: OK
fastapi_typer_t0.json: OK
pallets_flask_t0.json: OK
```

---

## 🔬 Running Baseline Evaluations & Ground Truth

### S0 Heuristic Baseline
To run the deterministic rule-based analyzer on a snapshot:
```bash
python3 scripts/s0_baseline.py benchmarks/snapshots/delgan_loguru_t0.json --output benchmarks/results/s0/delgan_loguru_s0.json
python3 scripts/s0_baseline.py benchmarks/snapshots/fastapi_typer_t0.json --output benchmarks/results/s0/fastapi_typer_s0.json
python3 scripts/s0_baseline.py benchmarks/snapshots/pallets_flask_t0.json --output benchmarks/results/s0/pallets_flask_s0.json
```

### Ground Truth Generation & Cohen's Kappa
To regenerate or inspect inter-rater reliability scores:
```bash
python3 scripts/prepare_ground_truth.py
```

---

## 🛡️ Safety & Read-Only Testing Protocol

1. **Strictly Read-Only against Upstream:**
   - **Never** post comments, issues, PRs, or labels to `Delgan/loguru`, `fastapi/typer`, or `pallets/flask`.
   - All tool testing must use read-only tokens, mocked clients, or isolated throwaway mirror repositories.
2. **Prompt Injection Defense:**
   - Always treat community issue and PR bodies as untrusted user input.
   - Never pass unescaped issue descriptions directly to execution engines or shell tools.
3. **Citation Requirement:**
   - Every claim in an evaluation brief must carry a direct link to an issue, PR, commit, or CI check URL that substantiates the statement.
