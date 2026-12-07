
# Requirements Traceability Matrix

## 1. Purpose

This document connects the Safe Scheduling and Agent
Reflection Challenge requirements to their implementation,
verification methods and supporting evidence.

## 2. Functional Requirements

| ID | Requirement | Implementation | Verification |
|---|---|---|---|
| FR-01 | Detect overlapping study sessions | agent/schedule_validator.py | test_overlapping_sessions |
| FR-02 | Allow non-overlapping sessions | agent/schedule_validator.py | test_non_overlapping_sessions |
| FR-03 | Allow sessions on different days | agent/schedule_validator.py | test_different_days |
| FR-04 | Allow consecutive sessions | agent/schedule_validator.py | test_consecutive_sessions |
| FR-05 | Detect invalid time ranges | agent/schedule_validator.py | test_invalid_time_range |
| FR-06 | Reject conflicting study plans | agent/reflection_agent.py | test_reflection_rejects_overlapping_plan |
| FR-07 | Prevent rejected plan delivery | agent/coordinator.py, run.py | test_coordinator_withholds_rejected_plan |
| FR-08 | Persist the Rejected request state | agent/states.py, agent/orchestrator.py | test_database_preserves_rejection |
| FR-09 | Preserve rejection reasons | agent/coordinator.py | test_database_preserves_rejection |
| FR-10 | Remove rejected plans from storage | adapters/sqlite_repository.py | test_database_preserves_rejection |
| FR-11 | Simulate conflicting calendar availability | adapters/fake_calendar.py, factories/calendar_factory.py | Conflict demonstration |

## 3. Non-Functional Requirements

| ID | Requirement | Implementation | Evidence |
|---|---|---|---|
| NFR-01 | Maintain existing functionality | Existing project components | Previous 13 automated tests |
| NFR-02 | Maintain modular architecture | Separate ScheduleValidator component | architecture.md |
| NFR-03 | Preserve persistent workflow evidence | SQLite repository and memory | inspect_database.py |
| NFR-04 | Support reproducible evaluation | evaluate_agent.py | Five controlled evaluation scenarios |
| NFR-05 | Support maintainability | Repository contracts and dependency injection | Structural diagram |
| NFR-06 | Provide clear documentation | docs/safe-scheduling/ | Markdown documentation |
| NFR-07 | Support safe failure handling | Reflection and coordination logic | Safe rejection integration tests |

## 4. Assignment Deliverable Traceability

| Deliverable | Supporting Evidence |
|---|---|
| Scheduling conflict detection | agent/schedule_validator.py |
| Safe agent reflection | agent/reflection_agent.py |
| Rejected plan handling | agent/coordinator.py |
| SQLite persistence | adapters/sqlite_repository.py |
| Additional automated tests | tests/test_safe_scheduling.py |
| Agent evaluation | evaluate_agent.py |
| Structural architecture diagram | architecture.md |
| Behavioral sequence diagram | sequence.md |
| Testing documentation | testing-evaluation.md |
| Requirements traceability | traceability.md |
| Project documentation | README.md |
| Version control | Git commits and pull request |
| Final demonstration | Presentation and live execution |

## 5. Verification Commands

### Normal planning

```bash
python run.py --reset-db
```

### Scheduling conflict

```bash
python run.py --reset-db --schedule-conflict
```

### SQLite inspection

```bash
python inspect_database.py
```

### Automated testing

```bash
python -m unittest discover -s tests -v
```

### Agent evaluation

```bash
python evaluate_agent.py
```

## 6. Requirements Coverage

The implementation addresses scheduling conflict detection,
reflection-based rejection, safe result delivery and
persistent rejection evidence.

Eight additional automated tests have been introduced,
bringing the total test suite to 21 tests.

The evaluator includes five controlled scenarios covering
successful planning, missing input, calendar failure and
scheduling conflicts.

## 7. Remaining Limitations

- Conflicting plans are rejected rather than rescheduled.
- Calendar availability uses deterministic simulated data.
- Supported calendar slots use weekday and time-range strings.
- Plan persistence and reflection are not atomic.
- Evaluation covers a limited number of controlled scenarios.

## 8. Conclusion

The traceability matrix provides a connection between
project requirements, implementation components,
automated tests and supporting documentation.
