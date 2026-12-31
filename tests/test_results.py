"""Contract tests independent of benchmark and candidate implementations."""

import json

import pytest
from pydantic import ValidationError

from agent_quality.results import EvaluationResult, ExecutionStatus, EvaluationStatus, Finding


@pytest.fixture
def result_data():
    return {
        "evaluation_id": "eval-1",
        "candidate_id": "candidate-1",
        "benchmark_version": "1.0",
        "evaluator_version": "1.0",
        "execution_status": "PASSED",
        "evaluation_status": "INCONCLUSIVE",
    }


def test_minimal_result_preserves_unavailable_values(result_data):
    result = EvaluationResult(**result_data)

    assert result.execution_status is ExecutionStatus.PASSED
    assert result.evaluation_status is EvaluationStatus.INCONCLUSIVE
    assert result.duration_seconds is None
    assert result.metrics == []
    assert result.findings == []


def test_json_round_trip_preserves_evidence_and_null_metric(result_data):
    result = EvaluationResult(
        **result_data,
        duration_seconds=1.25,
        metrics=[
            {"name": "pass_rate", "value": 0.0, "unit": "ratio"},
            {"name": "mutation_score", "value": None, "unit": "ratio"},
        ],
        findings=[{"summary": "Missing boundary scenario", "evidence": ["test-example"]}],
    )

    serialized = result.model_dump_json()
    assert json.loads(serialized)["metrics"][1]["value"] is None
    assert EvaluationResult.model_validate_json(serialized) == result


@pytest.mark.parametrize("status", list(ExecutionStatus))
def test_supports_each_execution_status(result_data, status):
    result_data["execution_status"] = status
    assert EvaluationResult(**result_data).execution_status is status


@pytest.mark.parametrize("status", list(EvaluationStatus))
def test_supports_each_evaluation_status(result_data, status):
    result_data["evaluation_status"] = status
    assert EvaluationResult(**result_data).evaluation_status is status


@pytest.mark.parametrize("field", ["evaluation_id", "candidate_id", "benchmark_version", "evaluator_version"])
def test_rejects_empty_identifiers_and_versions(result_data, field):
    result_data[field] = "  "
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data)


@pytest.mark.parametrize("field", ["execution_status", "evaluation_status"])
def test_rejects_unknown_status(result_data, field):
    result_data[field] = "UNKNOWN"
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data)


@pytest.mark.parametrize("duration", [-1, float("nan"), float("inf"), True, "1"])
def test_rejects_invalid_duration(result_data, duration):
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data, duration_seconds=duration)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), True, "1"])
def test_rejects_invalid_metric_values(result_data, value):
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data, metrics=[{"name": "metric", "value": value, "unit": "count"}])


def test_rejects_missing_metric_value_instead_of_inventing_one(result_data):
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data, metrics=[{"name": "metric", "unit": "count"}])


def test_rejects_unknown_fields_at_each_level(result_data):
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data, unexpected=True)
    with pytest.raises(ValidationError):
        EvaluationResult(**result_data, metrics=[{"name": "m", "value": 1, "unit": "count", "extra": 1}])


def test_assignment_remains_validated(result_data):
    result = EvaluationResult(**result_data)
    with pytest.raises(ValidationError):
        result.duration_seconds = -1
    assert result.duration_seconds is None


def test_results_do_not_share_mutable_defaults(result_data):
    first = EvaluationResult(**result_data)
    second = EvaluationResult(**result_data)
    first.findings.append(Finding(summary="observation"))
    assert second.findings == []