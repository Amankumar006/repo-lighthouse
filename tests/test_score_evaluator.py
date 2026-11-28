"""Unit tests for Dual-Metric Scoring Engine (scripts/score_evaluator.py)."""

import json
import os
import subprocess
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

import prepare_ground_truth
from score_evaluator import (
    evaluate_system_findings,
    load_golden_ground_truth
)


@pytest.fixture
def mock_gt_indexed():
    return {
        "test/repo": {
            1: {"number": 1, "needs_attention": True, "priority": "P1"},
            2: {"number": 2, "needs_attention": True, "priority": "P2"},
            3: {"number": 3, "needs_attention": False, "priority": "none"},
            4: {"number": 4, "needs_attention": True, "priority": "P3"}
        }
    }


def test_ground_truth_matching_rules(mock_gt_indexed):
    """Verify TP and FP classification according to locked matching criteria."""
    findings_report = {
        "repo": "test/repo",
        "total_evaluated_items": 4,
        "top_findings": [
            {"target_item": 1, "title": "Item 1"},  # TP
            {"target_item": 3, "title": "Item 3"}   # FP (needs_attention is False)
        ]
    }

    metrics = evaluate_system_findings(findings_report, mock_gt_indexed)
    assert metrics["n_findings"] == 2
    assert metrics["true_positives"] == 1
    assert metrics["false_positives"] == 1
    assert metrics["ground_truth_positives"] == 3
    assert metrics["precision"] == 0.5
    assert metrics["standard_recall"] == pytest.approx(1 / 3)
    assert metrics["normalized_recall"] == pytest.approx(1 / 3)  # min(10, 3) = 3


def test_safe_zero_division_on_empty_findings(mock_gt_indexed):
    """Verify safe zero division guard when N=0 (e.g. pallets/flask)."""
    findings_report = {
        "repo": "test/repo",
        "total_evaluated_items": 4,
        "top_findings": []
    }

    metrics = evaluate_system_findings(findings_report, mock_gt_indexed)
    assert metrics["n_findings"] == 0
    assert metrics["precision"] == 0.0
    assert metrics["standard_recall"] == 0.0
    assert metrics["normalized_recall"] == 0.0
    assert metrics["f1_score"] == 0.0
    assert metrics["f1_norm"] == 0.0
    assert metrics["top_5_hit_rate"] == 0.0


def test_composite_usefulness_calculation(mock_gt_indexed):
    """Verify composite usefulness formula calculation when adjudication data is supplied."""
    findings_report = {
        "repo": "test/repo",
        "total_evaluated_items": 4,
        "top_findings": [
            {"target_item": 1, "title": "Item 1"},
            {"target_item": 2, "title": "Item 2"}
        ]
    }

    adjudication = {
        "test/repo": {
            "mean_actionability": 2.0,
            "evidence_accuracy": 1.0,
            "unsupported_critical_claims": 0
        }
    }

    metrics = evaluate_system_findings(findings_report, mock_gt_indexed, adjudication)
    assert metrics["precision"] == 1.0
    assert metrics["standard_recall"] == pytest.approx(2 / 3)
    f1 = 2 * (1.0 * (2 / 3)) / (1.0 + (2 / 3))
    t5 = 1.0
    expected_score = 35 * f1 + 25 * t5 + 20 * (2.0 / 2.0) + 20 * 1.0 - 10 * 0
    assert metrics["usefulness_score"] == pytest.approx(expected_score)


def test_s0_baseline_reproduction():
    """Verify reproduction of pre-registered S0 metrics on real golden ground truth."""
    gt_file = os.path.join(PROJECT_ROOT, "benchmarks", "ground_truth", "golden_ground_truth.json")
    if not os.path.isfile(gt_file):
        pytest.skip("golden_ground_truth.json not found")

    gt_indexed = load_golden_ground_truth(gt_file)
    s0_loguru_path = os.path.join(PROJECT_ROOT, "benchmarks", "results", "s0", "delgan_loguru_s0.json")
    if os.path.isfile(s0_loguru_path):
        import json
        with open(s0_loguru_path, "r") as f:
            loguru_s0 = json.load(f)
        metrics = evaluate_system_findings(loguru_s0, gt_indexed)
        assert metrics["n_findings"] == 8
        assert metrics["true_positives"] == 8
        assert metrics["false_positives"] == 0
        assert metrics["precision"] == 1.0000
        assert metrics["standard_recall"] == pytest.approx(8 / 48, abs=1e-4)
        assert metrics["normalized_recall"] == pytest.approx(8 / 10, abs=1e-4)
        assert metrics["top_5_hit_rate"] == 1.0000


def test_cli_composite_with_adjudication_file(tmp_path):
    """Verify score_evaluator.py --composite --adjudication-file works end-to-end without error."""
    gt_path = tmp_path / "gt.json"
    finding_path = tmp_path / "finding.json"
    adj_path = tmp_path / "adjudication.json"

    gt_path.write_text(json.dumps([
        {"repo": "test/repo", "number": 1, "needs_attention": True, "priority": "P1"},
        {"repo": "test/repo", "number": 2, "needs_attention": True, "priority": "P2"},
        {"repo": "test/repo", "number": 3, "needs_attention": False, "priority": "none"},
    ]))
    finding_path.write_text(json.dumps({
        "system": "S2_test",
        "repo": "test/repo",
        "total_evaluated_items": 3,
        "top_findings": [
            {"target_item": 1, "title": "Item 1"},
            {"target_item": 2, "title": "Item 2"},
        ],
    }))
    adj_path.write_text(json.dumps({
        "test/repo": {
            "mean_actionability": 2.0,
            "evidence_accuracy": 1.0,
            "unsupported_critical_claims": 0,
        }
    }))

    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            os.path.join(PROJECT_ROOT, "scripts", "score_evaluator.py"),
            "--finding-files",
            str(finding_path),
            "--gt-file",
            str(gt_path),
            "--composite",
            "--adjudication-file",
            str(adj_path),
            "--json",
        ],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    parsed = json.loads(proc.stdout)
    metrics = parsed["S2_test"][0]
    assert metrics["actionability"] == 2.0
    assert metrics["evidence_accuracy"] == 1.0
    assert metrics["unsupported_critical_claims"] == 0
    assert metrics["usefulness_score"] == pytest.approx(35.0 * 1.0 + 25.0 * 1.0 + 20.0 * 1.0 + 20.0 * 1.0)


def test_prepare_ground_truth_cli_help_and_output_dir(tmp_path, monkeypatch):
    """Verify prepare_ground_truth.py --help exits 0 without writing files and supports --output-dir."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            os.path.join(PROJECT_ROOT, "scripts", "prepare_ground_truth.py"),
            "--help",
        ],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    assert "--output-dir" in proc.stdout
    assert list(tmp_path.iterdir()) == []

    default_args = prepare_ground_truth.parse_args([])
    assert default_args.output_dir == "benchmarks/ground_truth"

    custom_out = tmp_path / "gt_out"
    custom_args = prepare_ground_truth.parse_args(["--output-dir", str(custom_out)])
    assert custom_args.output_dir == str(custom_out)

    snapshots_dir = os.path.join(PROJECT_ROOT, "benchmarks", "snapshots")
    if os.path.isdir(snapshots_dir):
        monkeypatch.chdir(PROJECT_ROOT)
        prepare_ground_truth.main(output_dir=str(custom_out))
        expected_files = {
            "rater_1_labels.json",
            "rater_2_labels.json",
            "golden_ground_truth.json",
            "ground_truth_report.md",
        }
        assert {p.name for p in custom_out.iterdir()} == expected_files
        gold = json.loads((custom_out / "golden_ground_truth.json").read_text())
        assert len(gold) == 143
