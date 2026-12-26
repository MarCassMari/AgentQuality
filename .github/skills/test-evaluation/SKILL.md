---
name: test-evaluation
description: >
  Guide the implementation and validation of the core
  evaluation engine responsible for assessing the
  effectiveness, correctness, and reliability of
  AI-generated automated tests.
---

# AgentQuality — Test Evaluation Skill

## 1. Mission

Build an independent evaluation engine capable of
determining whether AI-generated automated tests
effectively validate software behavior and detect defects.

A passing test must never be considered sufficient
evidence of test quality.

## 2. Required Context

Before implementing any evaluation component:

- Read the AgentQuality Core Skill.
- Inspect the existing project architecture.
- Identify the current development phase.
- Read the benchmark business requirements.
- Inspect trusted reference tests.
- Identify existing evaluation contracts.

Do not assume that planned features already exist.

## 3. Core Objectives

The evaluation engine must progressively:

- Execute candidate test suites.
- Identify weak assertions.
- Detect false-positive test results.
- Measure defect detection effectiveness.
- Identify missing business scenarios.
- Evaluate boundary conditions.
- Detect misleading coverage metrics.
- Produce reproducible evaluation reports.
- Apply configurable quality gates.

## 4. Evaluation Pipeline

Implement the evaluation process incrementally:

1. Validate evaluation inputs.
2. Validate execution environment safety.
3. Execute candidate tests against the reference application.
4. Collect execution results.
5. Analyze assertion patterns.
6. Execute tests against controlled defective implementations.
7. Map evaluation evidence to business requirements.
8. Calculate available quality metrics.
9. Apply quality gates.
10. Generate a structured evaluation report.

Only implement stages required by the current
development phase.

## 5. Deterministic Evaluation

Prioritize objective and reproducible evidence.

Evaluate:

- Test execution status.
- Test collection errors.
- Assertion behavior.
- Expected exception handling.
- Boundary conditions.
- Negative scenarios.
- Code coverage.
- Mutation detection.
- Business requirement validation.

Distinguish between:

- Passed tests.
- Failed tests.
- Execution errors.
- Skipped tests.
- Timed-out executions.
- Invalid evaluation results.

Never classify an execution error as a detected
business defect without supporting evidence.

## 6. Assertion Analysis

Identify potentially ineffective patterns such as:

- Unconditional assertions.
- Assertions that only verify object existence.
- Assertions unrelated to business requirements.
- Exception handling that suppresses failures.
- Tests that do not verify observable behavior.
- Tests that modify expected results dynamically.

Static analysis findings are indicators, not definitive
proof of test quality.

Evaluate assertions within their business context.

## 7. Mutation Evaluation

Introduce controlled defects into benchmark applications.

Examples:

- Remove business validation.
- Invert conditional expressions.
- Modify boundary comparisons.
- Return incorrect calculated values.
- Suppress expected exceptions.

Execute candidate tests against both the reference
implementation and defective implementations.

Classify mutation results as:

- Killed.
- Survived.
- Invalid.
- Timed out.
- Unresolved.

Calculate mutation score using valid, classified mutants.

Document excluded mutants and unresolved results.

Never modify the trusted reference implementation
permanently.

## 8. Business Requirement Evaluation

Each business requirement must have a unique identifier.

Evaluation evidence should establish whether a candidate
test suite validates:

- Expected successful behavior.
- Invalid inputs.
- Boundary conditions.
- Expected failures.
- Business invariants.

Do not consider a requirement covered merely because
a test executes the corresponding source code.

## 9. Non-Deterministic Evaluation

Introduce LLM-based evaluation only after establishing
a reliable deterministic evaluation baseline.

LLM evaluators may assess:

- Semantic correctness.
- Requirement alignment.
- Scenario relevance.
- Scenario completeness.
- Unsupported assumptions.
- Reasoning quality.

Use structured rubrics and trusted reference judgments.

Record:

- Model identifier.
- Prompt version.
- Evaluation criteria.
- Evaluation results.
- Supporting evidence.
- Known limitations.

LLM judgments must not override critical deterministic
failures.

## 10. Evaluation Result Contract

Every evaluation should progressively support:

- Evaluation identifier.
- Candidate test suite identifier.
- Benchmark version.
- Evaluator version.
- Execution status.
- Execution duration.
- Available metrics.
- Findings.
- Supporting evidence.
- Quality gate results.
- Final evaluation status.

Supported final statuses:

- ACCEPTED
- REJECTED
- INCONCLUSIVE
- ERROR

Never fabricate missing metrics.

Report unavailable measurements explicitly.

## 11. Quality Gate Principles

Reject candidate test suites when critical requirements
are demonstrably violated.

Examples:

- Candidate tests fail against the trusted implementation.
- Candidate tests fail to detect critical known defects.
- Candidate tests attempt to bypass validation.
- Candidate tests modify trusted evaluation components.

Return INCONCLUSIVE when insufficient evidence exists
to establish an evaluation result.

Return ERROR when infrastructure or evaluation failures
prevent a valid assessment.

A high aggregate score must not override a critical
quality gate failure.

## 12. Security Requirements

Treat AI-generated tests as untrusted executable code.

Do not execute untrusted candidates directly on the
developer's host environment.

Enforce appropriate isolation, resource limits,
filesystem restrictions, network restrictions,
and execution timeouts.

Protect reference implementations, trusted tests,
evaluation criteria, and quality gate configurations.

Candidate tests must not control their own
evaluation results.

## 13. Implementation Strategy

Follow incremental development.

### MVP

- Support Pytest.
- Use manually authored, trusted candidate fixtures.
- Implement a deterministic test runner.
- Capture structured execution results.
- Generate JSON reports.
- Implement tests for the evaluator itself.

### Second Stage

- Add static assertion analysis.
- Introduce controlled mutations.
- Calculate defect detection metrics.
- Implement quality gates.

### Third Stage

- Establish secure execution isolation.
- Integrate AI-generated candidate tests.
- Implement semantic LLM evaluations.
- Introduce additional testing framework adapters.

Avoid introducing external AI services, databases,
cloud infrastructure, or dashboards into the MVP
unless explicitly required.

## 14. Definition of Done

An evaluation component is complete when:

- Its responsibility is clearly defined.
- Its behavior is covered by automated tests.
- Effective and ineffective candidates are evaluated.
- Execution errors are handled explicitly.
- Evaluation results are reproducible.
- Metrics have documented definitions.
- Security limitations are documented.
- Trusted evaluation components remain protected.
- No evaluation results are fabricated.

## 15. Coding Assistant Instructions

When implementing evaluation features:

1. Inspect existing code before making changes.
2. Propose the smallest viable implementation.
3. Explain architectural decisions and trade-offs.
4. Separate execution from evaluation logic.
5. Keep evaluators independent of AI providers.
6. Prefer explicit interfaces and structured results.
7. Write automated tests for new behavior.
8. Never weaken validation to obtain passing results.
9. Report actual execution results only.
10. Identify unresolved risks and limitations.
11. Do not implement future stages prematurely.
12. Request approval before significant architectural changes.

The objective is reliable evaluation, not merely
successful test execution.
