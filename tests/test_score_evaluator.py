"""Unit tests for Dual-Metric Scoring Engine (scripts/score_evaluator.py)."""

import os
import sys
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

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
