
# Safe Scheduling and Agent Reflection Challenge

## Overview

This extension improves the Study Planning Agent by introducing
scheduling conflict detection and safe rejection of invalid study plans.

The original agent could detect duplicate calendar slots but could not
detect partially overlapping time ranges. This extension addresses that
limitation through a dedicated ScheduleValidator component.

## Objectives

- Detect overlapping study sessions.
- Reject invalid study plans during reflection.
- Prevent rejected plans from being displayed to the student.
- Remove rejected plans from persistent plan storage.
- Preserve rejection reasons and request history in SQLite.
- Maintain compatibility with previous automated tests.

## Implementation

The ScheduleValidator compares calendar time ranges and identifies
overlapping study sessions.

The ReflectionAgent uses the validator alongside the existing
assignment coverage, session duration and duplicate slot checks.

The AgentCoordinator returns no plan when reflection rejects a
candidate. The request state is updated to Rejected, the rejected
plan is removed from SQLite, and the rejection reasons are preserved
in agent memory.

## Demonstration Commands

Normal planning:

```bash
python run.py --reset-db
```

Scheduling conflict:

```bash
python run.py --reset-db --schedule-conflict
```

Missing input:

```bash
python run.py --reset-db --no-assignments
```

Calendar failure:

```bash
python run.py --reset-db --calendar-fail
```

Database inspection:

```bash
python inspect_database.py
```

Automated testing:

```bash
python -m unittest discover -s tests -v
```

Agent evaluation:

```bash
python evaluate_agent.py
```

## Limitations

- Calendar slots use predefined weekday and time-range strings.
- The calendar adapter uses simulated availability.
- Conflicting plans are rejected rather than automatically rescheduled.
- Candidate plans are initially persisted and removed after rejection.
- The persistence and reflection operations are not atomic.

## Supporting Documentation

- [Architecture](architecture.md)
- [Sequence Diagram](sequence.md)
- [Testing and Evaluation](testing-evaluation.md)
- [Requirements Traceability](traceability.md)
