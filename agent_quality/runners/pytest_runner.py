"""Controlled runner for executing manually approved Pytest suites."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from agent_quality.results import (
    EvaluationResult,
    EvaluationStatus,
    ExecutionStatus,
    Finding,
    Metric,
)


class PytestRunner:
    """Execute a suite from an allowlisted repository location."""

    def __init__(
        self,
        project_root: str | Path | None = None,
        evaluator_version: str = "1.0",
        timeout_seconds: float = 300.0,
    ) -> None:
        self.project_root = (
            Path(project_root).resolve()
            if project_root is not None
            else Path(__file__).resolve().parents[2]
        )
        self.evaluator_version = evaluator_version
        self.timeout_seconds = timeout_seconds

    def run_suite(
        self,
        suite_path: str | Path,
        *,
        evaluation_id: str,
        candidate_id: str,
        benchmark_version: str,
    ) -> EvaluationResult:
        """Run an allowlisted suite and produce a domain-independent result."""
        resolved_suite = Path(suite_path).resolve()
        self._validate_suite(resolved_suite)

        with tempfile.TemporaryDirectory(prefix="agentquality-") as temp_directory:
            junit_path = Path(temp_directory) / "pytest.xml"
            command = [
                sys.executable,
                "-m",
                "pytest",
                str(resolved_suite),
                "-q",
                f"--junitxml={junit_path}",
            ]

            started = time.perf_counter()
            try:
                completed = subprocess.run(
                    command,
                    cwd=self.project_root,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                duration = time.perf_counter() - started
                return EvaluationResult(
                    evaluation_id=evaluation_id,
                    candidate_id=candidate_id,
                    benchmark_version=benchmark_version,
                    evaluator_version=self.evaluator_version,
                    execution_status=ExecutionStatus.TIMED_OUT,
                    evaluation_status=EvaluationStatus.ERROR,
                    duration_seconds=duration,
                    findings=[Finding(summary="Pytest execution timed out", evidence=[f"Timeout: {self.timeout_seconds} seconds"])],
                )

            duration = time.perf_counter() - started
            execution_status = self._status_from_exit_code(completed.returncode)
            evaluation_status = (
                EvaluationStatus.ERROR
                if execution_status in {ExecutionStatus.ERROR, ExecutionStatus.TIMED_OUT}
                else EvaluationStatus.INCONCLUSIVE
            )
            metrics = self._metrics_from_junit(junit_path)
            findings = [
                Finding(
                    summary="Pytest process completed",
                    evidence=[f"Exit code: {completed.returncode}"],
                )
            ]

            if completed.returncode == 5:
                findings.append(Finding(summary="No tests were collected"))

            return EvaluationResult(
                evaluation_id=evaluation_id,
                candidate_id=candidate_id,
                benchmark_version=benchmark_version,
                evaluator_version=self.evaluator_version,
                execution_status=execution_status,
                evaluation_status=evaluation_status,
                duration_seconds=duration,
                metrics=metrics,
                findings=findings,
            )

    def _validate_suite(self, suite_path: Path) -> None:
        allowed_roots = (
            self.project_root / "tests",
            self.project_root / "candidates/good",
            self.project_root / "candidates/bad",
        )

        if not suite_path.is_file():
            raise ValueError(f"Suite does not exist: {suite_path}")

        if not any(suite_path == root or root in suite_path.parents for root in allowed_roots):
            raise ValueError("Suite is outside the allowlisted trusted or candidate directories")

    @staticmethod
    def _status_from_exit_code(return_code: int) -> ExecutionStatus:
        if return_code == 0:
            return ExecutionStatus.PASSED
        if return_code == 1:
            return ExecutionStatus.FAILED
        if return_code == 5:
            return ExecutionStatus.SKIPPED
        return ExecutionStatus.ERROR

    @staticmethod
    def _metrics_from_junit(junit_path: Path) -> list[Metric]:
        if not junit_path.is_file():
            return []

        try:
            root = ElementTree.parse(junit_path).getroot()
        except (ElementTree.ParseError, OSError):
            return []

        suites = [root] if root.tag == "testsuite" else root.findall(".//testsuite")
        totals = {"tests": 0.0, "failures": 0.0, "errors": 0.0, "skipped": 0.0, "time": 0.0}
        for suite in suites:
            for key in totals:
                totals[key] += float(suite.attrib.get(key, "0"))

        return [
            Metric(name="test_count", value=totals["tests"], unit="count"),
            Metric(name="failure_count", value=totals["failures"], unit="count"),
            Metric(name="error_count", value=totals["errors"], unit="count"),
            Metric(name="skipped_count", value=totals["skipped"], unit="count"),
            Metric(name="pytest_duration", value=totals["time"], unit="seconds"),
        ]
