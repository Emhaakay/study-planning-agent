import io
import tempfile

from contextlib import redirect_stdout
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from adapters.fake_calendar import FakeCalendarAdapter
from adapters.logging_calendar import LoggingCalendarDecorator
from adapters.sqlite_database import connect, initialize_database
from adapters.sqlite_memory import SQLiteMemoryStore
from adapters.sqlite_repository import SQLiteStudyRepository

from agent.orchestrator import StudyPlanningOrchestrator
from agent.planner import Planner
from agent.planning_policy import PlanningPolicy
from agent.planning_agent import PlanningAgent
from agent.reflection_agent import ReflectionAgent
from agent.coordinator import AgentCoordinator

from domain.models import Assignment, Student


@dataclass
class EvaluationResult:

    name: str
    task_success: bool
    behavior_correct: bool
    final_state: str
    tool_status: str
    error_category: str
    safe_rejection: bool


def build_application(
    database,
    calendar_should_fail=False,
    schedule_conflict=False
):

    initialize_database(database)

    policy = PlanningPolicy()

    memory = SQLiteMemoryStore(database)
    repository = SQLiteStudyRepository(database)

    calendar = LoggingCalendarDecorator(
        FakeCalendarAdapter(
            should_fail=calendar_should_fail,
            schedule_conflict=schedule_conflict
        )
    )

    orchestrator = StudyPlanningOrchestrator(
        planner=Planner(policy=policy),
        calendar=calendar,
        memory=memory,
        repository=repository
    )

    planning_agent = PlanningAgent(orchestrator)
    reflection_agent = ReflectionAgent(policy)

    return AgentCoordinator(
        planning_agent,
        reflection_agent,
        memory
    )


def evaluate_scenario(
    name,
    assignments,
    should_fail,
    expected_state,
    expected_tool,
    schedule_conflict=False
):

    with tempfile.TemporaryDirectory() as folder:

        database = Path(folder) / "evaluation.db"

        application = build_application(
            database,
            calendar_should_fail=should_fail,
            schedule_conflict=schedule_conflict
        )

        student = Student(
            student_id=1,
            name="Evaluation Student"
        )

        with redirect_stdout(io.StringIO()):

            plan = application.run(
                student=student,
                assignments=assignments
            )

        connection = connect(database)

        try:

            state = connection.execute(
                "SELECT status FROM planning_requests "
                "ORDER BY request_id DESC LIMIT 1"
            ).fetchone()[0]

            row = connection.execute(
                "SELECT status FROM tool_calls "
                "ORDER BY tool_call_id DESC LIMIT 1"
            ).fetchone()

            plan_count = connection.execute(
                "SELECT COUNT(*) FROM study_plans"
            ).fetchone()[0]

            item_count = connection.execute(
                "SELECT COUNT(*) FROM plan_items"
            ).fetchone()[0]

            rejection_count = connection.execute(
                """
                SELECT COUNT(*) FROM memory_events
                WHERE message LIKE '%Scheduling conflict%'
                AND request_id IS NOT NULL
                """
            ).fetchone()[0]

        finally:
            connection.close()

        tool = row[0] if row is not None else "NOT_CALLED"

        # A successful task must return a valid stored plan.
        success = (
            plan is not None
            and len(plan.items) > 0
            and state == "Completed"
            and plan_count == 1
            and item_count == len(plan.items)
        )

        # A rejected plan must not be returned or retained.
        safe_rejection = (
            state == "Rejected"
            and plan is None
            and plan_count == 0
            and item_count == 0
            and rejection_count > 0
        )

        correct = (
            state == expected_state
            and tool == expected_tool
        )

        if expected_state == "Rejected":
            correct = correct and safe_rejection

        elif expected_state == "Completed":
            correct = correct and success

        else:
            correct = (
                correct
                and (plan is None or len(plan.items) == 0)
                and plan_count == 0
                and item_count == 0
            )

        if success:
            error = "none"

        elif state == "WaitingForInput":
            error = "missing_input"

        elif state == "Failed" and tool == "FAILED":
            error = "tool_failure"

        elif safe_rejection:
            error = "schedule_conflict"

        else:
            error = "unexpected"

        return EvaluationResult(
            name,
            success,
            correct,
            state,
            tool,
            error,
            safe_rejection
        )


def main():

    standard = [
        Assignment(
            701, "Standard Planning",
            date(2026, 11, 15), 3.0, 1
        )
    ]

    short = [
        Assignment(
            702, "Short Planning",
            date(2026, 11, 16), 1.0, 1
        )
    ]

    outage = [
        Assignment(
            703, "Tool Failure",
            date(2026, 11, 17), 2.0, 1
        )
    ]

    conflict = [
        Assignment(
            704, "Networking",
            date(2026, 11, 18), 2.0, 1
        ),

        Assignment(
            705, "Cybersecurity",
            date(2026, 11, 19), 2.0, 2
        )
    ]

    results = [

        evaluate_scenario(
            "standard_success",
            standard, False,
            "Completed", "SUCCESS"
        ),

        evaluate_scenario(
            "short_success",
            short, False,
            "Completed", "SUCCESS"
        ),

        evaluate_scenario(
            "missing_input",
            [], False,
            "WaitingForInput", "NOT_CALLED"
        ),

        evaluate_scenario(
            "calendar_failure",
            outage, True,
            "Failed", "FAILED"
        ),

        evaluate_scenario(
            "schedule_conflict",
            conflict, False,
            "Rejected", "SUCCESS",
            schedule_conflict=True
        )
    ]

    task_successes = sum(
        result.task_success for result in results
    )

    correct_behaviors = sum(
        result.behavior_correct for result in results
    )

    feasible_cases = results[:2]

    reliable_successes = sum(
        result.task_success for result in feasible_cases
    )

    conflict_cases = [
        result for result in results
        if result.name == "schedule_conflict"
    ]

    safe_rejections = sum(
        result.safe_rejection for result in conflict_cases
    )

    error_counts = {
        key: sum(r.error_category == key for r in results)
        for key in (
            "missing_input",
            "tool_failure",
            "schedule_conflict",
            "unexpected"
        )
    }

    print("AGENT EVALUATION REPORT")

    for result in results:

        print(
            f"SCENARIO -> {result.name}: "
            f"task_success={result.task_success}, "
            f"behavior_correct={result.behavior_correct}, "
            f"state={result.final_state}, "
            f"tool={result.tool_status}, "
            f"error={result.error_category}, "
            f"safe_rejection={result.safe_rejection}"
        )

    print(
        f"TASK SUCCESS RATE -> "
        f"{task_successes}/{len(results)} = "
        f"{task_successes / len(results) * 100:.1f}%"
    )

    print(
        f"CONTROLLED BEHAVIOR RATE -> "
        f"{correct_behaviors}/{len(results)} = "
        f"{correct_behaviors / len(results) * 100:.1f}%"
    )

    print(
        f"GOAL COMPLETION RELIABILITY -> "
        f"{reliable_successes}/{len(feasible_cases)} = "
        f"{reliable_successes / len(feasible_cases) * 100:.1f}%"
    )

    print(
        f"SAFE REJECTION RATE -> "
        f"{safe_rejections}/{len(conflict_cases)} = "
        f"{safe_rejections / len(conflict_cases) * 100:.1f}%"
    )

    print(
        "ERROR ANALYSIS -> "
        f"missing_input={error_counts['missing_input']}, "
        f"tool_failure={error_counts['tool_failure']}, "
        f"schedule_conflict={error_counts['schedule_conflict']}, "
        f"unexpected={error_counts['unexpected']}"
    )

    traces_correct = all(
        result.behavior_correct for result in results
    )

    label = "matched" if traces_correct else "DID NOT MATCH"

    print(
        "TRACE INSPECTION -> final states, tool outcomes "
        "and persistence checks "
        f"{label} all five expected scenarios"
    )


if __name__ == "__main__":
    main()