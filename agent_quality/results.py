"""Domain-independent data contracts for evaluation results.

These models describe evidence; they do not execute tests or decide quality gates.
"""

from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, strict=True)]
FiniteNumber = Annotated[float, Field(strict=True, allow_inf_nan=False)]
DurationSeconds = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False)]


class ExecutionStatus(str, Enum):
    """Observable execution states, independent of the final evaluation."""

    NOT_RUN = "NOT_RUN"
    PASSED = "PASSED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    TIMED_OUT = "TIMED_OUT"
    ERROR = "ERROR"


class EvaluationStatus(str, Enum):
    """Possible outcomes of an evaluation, not a pass/fail test result."""

    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    INCONCLUSIVE = "INCONCLUSIVE"
    ERROR = "ERROR"


class ContractModel(BaseModel):
    """Reject unknown fields and validate subsequent assignment."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class Metric(ContractModel):
    """A named measurement; a null value means unavailable, not zero."""

    name: NonEmptyString
    value: FiniteNumber | None
    unit: NonEmptyString


class Finding(ContractModel):
    """An observation and the evidence provided to support it."""

    summary: NonEmptyString
    evidence: list[NonEmptyString] = Field(default_factory=list)


class EvaluationResult(ContractModel):
    """Versioned identities and observed data for a single evaluation."""

    evaluation_id: NonEmptyString
    candidate_id: NonEmptyString
    benchmark_version: NonEmptyString
    evaluator_version: NonEmptyString
    execution_status: ExecutionStatus
    evaluation_status: EvaluationStatus
    duration_seconds: DurationSeconds | None = None
    metrics: list[Metric] = Field(default_factory=list)
    findings: list[Finding] = Field(default_factory=list)