
# Testing and Agent Evaluation

## 1. Testing Strategy

The project uses Python's unittest framework to verify
individual components and their interactions.

The final extension retains the 13 previous automated
tests and introduces 8 additional tests for scheduling
validation, reflection, coordination and persistence.

## 2. New Automated Tests

| Test | Purpose |
|---|---|
| test_overlapping_sessions | Detect overlapping time ranges |
| test_non_overlapping_sessions | Accept separate time ranges |
| test_different_days | Allow sessions on different days |
| test_consecutive_sessions | Allow consecutive sessions |
| test_invalid_time_range | Detect invalid time ranges |
| test_reflection_rejects_overlapping_plan | Verify reflection rejection |
| test_coordinator_withholds_rejected_plan | Prevent unsafe plan delivery |
| test_database_preserves_rejection | Verify SQLite rejection evidence |

## 3. Test Summary

| Category | Number of tests |
|---|---:|
| Previous automated tests | 13 |
| New unit tests | 5 |
| New integration tests | 3 |
| Total automated tests | 21 |

Run the complete test suite using:

```bash
python -m unittest discover -s tests -v
```

Expected result:

```text
Ran 21 tests
OK
```

## 4. Agent Evaluation

The evaluator uses five controlled scenarios.
Each scenario runs in an isolated temporary SQLite database.

The evaluation checks task completion, final request state,
calendar tool outcomes, safe rejection and persistence.

| Scenario | Expected state | Task success | Correct behavior |
|---|---|---|---|
| Standard success | Completed | Yes | Yes |
| Short success | Completed | Yes | Yes |
| Missing input | WaitingForInput | No | Yes |
| Calendar failure | Failed | No | Yes |
| Scheduling conflict | Rejected | No | Yes |

Run the evaluator using:

```bash
python evaluate_agent.py
```

## 5. Evaluation Metrics

| Metric | Expected result |
|---|---:|
| Task success rate | 40% (2/5) |
| Controlled behavior rate | 100% (5/5) |
| Goal completion reliability | 100% (2/2) |
| Safe rejection rate | 100% (1/1) |

The task success rate is 40% because three scenarios
deliberately test situations where a valid study plan
should not be produced.

The controlled behavior rate measures whether the agent
responds correctly to each expected scenario.

Goal completion reliability measures successful planning
among the two scenarios designed for successful completion.

The safe rejection rate measures whether the conflicting
plan is rejected, withheld and removed from plan storage.

## 6. SQLite Persistence Evidence

Run the scheduling conflict scenario:

```bash
python run.py --reset-db --schedule-conflict
python inspect_database.py
```

Expected database evidence:

| Table | Expected result |
|---|---|
| students | 1 record |
| assignments | 2 records |
| planning_requests | 1 rejected request |
| study_plans | 0 records |
| plan_items | 0 records |
| memory_events | Rejection reasons preserved |
| tool_calls | 1 successful calendar call |

The successful calendar call does not imply successful
planning. The calendar tool returns availability, but
reflection determines whether the generated plan is safe.

## 7. Error Analysis

The evaluation covers three controlled error categories:

- Missing assignment input.
- Calendar service failure.
- Scheduling conflicts.

The expected number of unexpected errors is zero.

## 8. Evaluation Limitations

The evaluation uses deterministic calendar data and a
limited number of scenarios.

A 100% safe rejection rate within this evaluation does
not guarantee detection of every possible scheduling conflict.

The current system rejects conflicting plans instead of
automatically generating alternative schedules.

Candidate plans are initially persisted before reflection,
meaning approval and persistence are not atomic.

Future improvements could introduce automatic rescheduling,
more calendar formats and atomic approval transactions.

## 9. Conclusion

The additional tests and evaluation scenarios verify
the intended safe scheduling behavior while maintaining
the existing planning functionality.
