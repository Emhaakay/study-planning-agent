
# Safe Scheduling Architecture

## Architecture Overview

The extension preserves the existing layered architecture and
dependency injection approach.

Scheduling validation is separated from planning, reflection,
coordination and persistence responsibilities.

## Structural Diagram

```mermaid
classDiagram

class AgentCoordinator {
    +run(student, assignments)
}

class PlanningAgent {
    +execute(student, assignments)
}

class StudyPlanningOrchestrator {
    +generate_plan(student, assignments)
    +move_to(new_state, request_id)
}

class ReflectionAgent {
    +review(assignments, plan)
}

class ScheduleValidator {
    +parse_slot(slot)
    +has_overlap(first_slot, second_slot)
    +find_conflicts(plan)
}

class Planner {
    +create_plan(student, assignments, availability)
}

class PlanningPolicy {
    +session_hours(estimated_hours)
}

class StudyRepository {
    +save_plan(plan)
    +delete_plan(plan_id)
    +update_request_state(request_id, state)
}

class SQLiteStudyRepository

class MemoryStore
class SQLiteMemoryStore

AgentCoordinator --> PlanningAgent
AgentCoordinator --> ReflectionAgent
AgentCoordinator --> MemoryStore

PlanningAgent --> StudyPlanningOrchestrator

StudyPlanningOrchestrator --> Planner
StudyPlanningOrchestrator --> StudyRepository
StudyPlanningOrchestrator --> MemoryStore

Planner --> PlanningPolicy

ReflectionAgent --> PlanningPolicy
ReflectionAgent --> ScheduleValidator

StudyRepository <|.. SQLiteStudyRepository
MemoryStore <|.. SQLiteMemoryStore
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| ScheduleValidator | Detect overlapping time ranges |
| ReflectionAgent | Validate generated study plans |
| PlanningAgent | Request candidate plan generation |
| AgentCoordinator | Coordinate planning and reflection decisions |
| StudyPlanningOrchestrator | Manage workflow and persistent state |
| SQLiteStudyRepository | Store and remove study plans |
| SQLiteMemoryStore | Preserve workflow and rejection evidence |

## SOLID Principles

### Single Responsibility Principle

ScheduleValidator focuses only on scheduling validation.
ReflectionAgent focuses on reviewing generated plans.

### Open/Closed Principle

Scheduling validation is introduced through a separate component,
reducing the need to modify the core planning algorithm.

### Dependency Inversion Principle

The orchestrator uses injected persistence, memory and calendar
dependencies instead of constructing concrete adapters internally.

## Safety Decision

A candidate plan is reviewed before being returned to the student.

If reflection rejects the candidate, the coordinator updates the
request state, records the rejection reasons, removes the candidate
from plan storage and returns None.
