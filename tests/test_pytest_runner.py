"""Tests for the controlled Pytest runner."""

from pathlib import Path
import subprocess

import pytest

from agent_quality.results import EvaluationStatus, ExecutionStatus
from agent_quality.runners.pytest_runner import PytestRunner


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_runs_allowlisted_suite_and_returns_metrics():
    runner = PytestRunner(project_root=PROJECT_ROOT)

    result = runner.run_suite(
        PROJECT_ROOT / "tests/test_payment_service.py",
        evaluation_id="eval-payment",
        candidate_id="trusted-reference",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.PASSED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE
    assert result.duration_seconds is not None
    assert result.duration_seconds >= 0

    metrics = {metric.name: metric.value for metric in result.metrics}
    assert metrics["test_count"] >= 27
    assert metrics["failure_count"] == 0
    assert metrics["error_count"] == 0


def test_runs_effective_candidate_separately():
    runner = PytestRunner(project_root=PROJECT_ROOT)

    result = runner.run_suite(
        PROJECT_ROOT / "candidates/good/test_effective_withdrawals.py",
        evaluation_id="eval-effective",
        candidate_id="effective-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.PASSED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE


def test_runs_ineffective_candidate_and_preserves_execution_status():
    runner = PytestRunner(project_root=PROJECT_ROOT)

    result = runner.run_suite(
        PROJECT_ROOT / "candidates/bad/test_ineffective_withdrawals.py",
        evaluation_id="eval-ineffective",
        candidate_id="ineffective-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.PASSED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE


def test_rejects_suite_outside_allowlisted_directories(tmp_path):
    runner = PytestRunner(project_root=PROJECT_ROOT)
    outside_suite = tmp_path / "test_outside.py"
    outside_suite.write_text("def test_example():\n    assert True\n", encoding="utf-8")

    with pytest.raises(ValueError, match="outside"):
        runner.run_suite(
            outside_suite,
            evaluation_id="eval-outside",
            candidate_id="outside-candidate",
            benchmark_version="1.0",
        )


def test_rejects_missing_suite():
    runner = PytestRunner(project_root=PROJECT_ROOT)

    with pytest.raises(ValueError, match="does not exist"):
        runner.run_suite(
            PROJECT_ROOT / "tests/missing_test.py",
            evaluation_id="eval-missing",
            candidate_id="missing-candidate",
            benchmark_version="1.0",
        )


def test_maps_process_error(monkeypatch, tmp_path):
    suite = tmp_path / "tests/test_example.py"
    suite.parent.mkdir()
    suite.write_text("def test_example():\n    assert True\n", encoding="utf-8")
    runner = PytestRunner(project_root=tmp_path)

    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 2, "", "collection error"),
    )

    result = runner.run_suite(
        suite,
        evaluation_id="eval-error",
        candidate_id="error-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.ERROR
    assert result.evaluation_status is EvaluationStatus.ERROR


def test_maps_failed_execution(monkeypatch, tmp_path):
    suite = tmp_path / "tests/test_example.py"
    suite.parent.mkdir()
    suite.write_text("def test_example():\n    assert False\n", encoding="utf-8")
    runner = PytestRunner(project_root=tmp_path)

    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 1, "", "one failure"),
    )

    result = runner.run_suite(
        suite,
        evaluation_id="eval-failed",
        candidate_id="failed-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.FAILED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE


def test_maps_timeout(monkeypatch, tmp_path):
    suite = tmp_path / "tests/test_example.py"
    suite.parent.mkdir()
    suite.write_text("def test_example():\n    pass\n", encoding="utf-8")
    runner = PytestRunner(project_root=tmp_path, timeout_seconds=0.01)

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], 0.01)

    monkeypatch.setattr(subprocess, "run", timeout)

    result = runner.run_suite(
        suite,
        evaluation_id="eval-timeout",
        candidate_id="timeout-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.TIMED_OUT
    assert result.evaluation_status is EvaluationStatus.ERROR
    assert result.duration_seconds is not None


def test_maps_no_tests_collected(monkeypatch, tmp_path):
    suite = tmp_path / "tests/test_example.py"
    suite.parent.mkdir()
    suite.write_text("def helper():\n    return True\n", encoding="utf-8")
    runner = PytestRunner(project_root=tmp_path)

    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 5, "", "no tests collected"),
    )

    result = runner.run_suite(
        suite,
        evaluation_id="eval-no-tests",
        candidate_id="no-tests-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.SKIPPED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE
    assert result.findings[-1].summary == "No tests were collected"


def test_handles_malformed_junit_xml(monkeypatch, tmp_path):
    suite = tmp_path / "tests/test_example.py"
    suite.parent.mkdir()
    suite.write_text("def test_example():\n    assert True\n", encoding="utf-8")
    runner = PytestRunner(project_root=tmp_path)

    def malformed_junit(command, **kwargs):
        junit_argument = next(argument for argument in command if argument.startswith("--junitxml="))
        junit_path = Path(junit_argument.split("=", 1)[1])
        junit_path.write_text("<not-valid", encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", malformed_junit)

    result = runner.run_suite(
        suite,
        evaluation_id="eval-malformed",
        candidate_id="malformed-candidate",
        benchmark_version="1.0",
    )

    assert result.execution_status is ExecutionStatus.PASSED
    assert result.metrics == []
