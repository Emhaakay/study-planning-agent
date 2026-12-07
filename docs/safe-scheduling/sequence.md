
# Safe Scheduling Sequence Diagram

## Overview

The sequence diagram illustrates the interaction between
the student, coordinator, planning agent, orchestrator,
reflection agent, schedule validator and SQLite storage.

The workflow supports both successful plan acceptance
and safe rejection of conflicting study plans.

## Behavioral Sequence Diagram

```mermaid
sequenceDiagram
    actor Student
    participant App as run.py
    participant C as AgentCoordinator
    participant P as PlanningAgent
    participant O as Orchestrator
    participant Cal as CalendarAdapter
    participant R as ReflectionAgent
    participant V as ScheduleValidator
    participant DB as SQLite

    Student->>App: Request study plan
    App->>C: run(student, assignments)
    C->>P: execute(student, assignments)
    P->>O: generate_plan()

    O->>DB: Save student and assignments
    O->>DB: Create planning request
    O->>Cal: get_availability()
    Cal-->>O: Calendar slots
    O->>DB: Save candidate plan
    O->>DB: Update state to Completed
    O-->>P: Candidate plan
    P-->>C: Candidate plan

    C->>R: review(assignments, plan)
    R->>V: find_conflicts(plan)
    V-->>R: Detected conflicts
    R-->>C: Reflection result

    alt Plan accepted
        C->>DB: Record acceptance in memory
        C-->>App: Return approved plan
        App-->>Student: Display study plan
    else Plan rejected
        C->>O: move_to(Rejected, request_id)
        O->>DB: Update request state
        C->>DB: Record rejection reasons
        C->>DB: Delete rejected plan and items
        C-->>App: Return None
        App-->>Student: Display rejection message
    end
```

## Successful Scenario

1. The student requests a study plan.
2. The planning agent generates a candidate plan.
3. The reflection agent checks the plan.
4. The schedule validator detects no conflicts.
5. The coordinator records the acceptance.
6. The valid plan is returned and displayed.

## Rejected Scenario

1. The calendar adapter returns overlapping slots.
2. The planning agent generates a candidate plan.
3. The reflection agent detects a scheduling conflict.
4. The coordinator changes the request state to Rejected.
5. The rejection reasons are recorded in SQLite memory.
6. The rejected plan and its items are removed.
7. The coordinator returns None.
8. The student receives a rejection message.

## Controlled Early Exits

When assignments are missing, the orchestrator enters
the WaitingForInput state.

When the calendar tool fails, the orchestrator enters
the Failed state.

In both situations, reflection is skipped because
no completed candidate plan is available.

## Persistence Limitation

The candidate is initially saved before reflection.
Rejected candidates are removed afterward.

A future improvement would be to persist approved plans
only after successful reflection or use an atomic
transaction for final approval and persistence.
