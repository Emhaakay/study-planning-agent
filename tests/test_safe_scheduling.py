import unittest

import tempfile
import sqlite3

from pathlib import Path

from agent.planner import Planner
from agent.orchestrator import StudyPlanningOrchestrator
from agent.planning_agent import PlanningAgent
from agent.coordinator import AgentCoordinator
from agent.states import AgentState

from adapters.fake_calendar import FakeCalendarAdapter
from adapters.sqlite_repository import SQLiteStudyRepository
from adapters.sqlite_memory import SQLiteMemoryStore
from adapters.sqlite_database import initialize_database

from agent.schedule_validator import ScheduleValidator
from datetime import date

from agent.reflection_agent import ReflectionAgent
from agent.planning_policy import PlanningPolicy
from domain.models import Student, Assignment, StudyPlan, PlanItem


class TestSafeScheduling(unittest.TestCase):

    def setUp(self):
        self.validator = ScheduleValidator()

    # Test overlapping study sessions.
    def test_overlapping_sessions(self):
        result = self.validator.has_overlap(
            "Monday 14:00-16:00",
            "Monday 15:00-17:00"
        )

        self.assertTrue(result)

    # Test sessions that do not overlap.
    def test_non_overlapping_sessions(self):
        result = self.validator.has_overlap(
            "Monday 10:00-12:00",
            "Monday 14:00-16:00"
        )

        self.assertFalse(result)

    # Test sessions scheduled on different days.
    def test_different_days(self):
        result = self.validator.has_overlap(
            "Monday 14:00-16:00",
            "Tuesday 14:00-16:00"
        )

        self.assertFalse(result)

    # Test sessions where one starts when another ends.
    def test_consecutive_sessions(self):
        result = self.validator.has_overlap(
            "Monday 14:00-16:00",
            "Monday 16:00-18:00"
        )

        self.assertFalse(result)

    # Test an invalid calendar time range.
    def test_invalid_time_range(self):
        with self.assertRaises(ValueError):
            self.validator.parse_slot(
                "Monday 16:00-14:00"
            )

class TestSafeReflection(unittest.TestCase):

    def test_reflection_rejects_overlapping_plan(self):

        student = Student(student_id=1, name="Test Student")

        assignment1 = Assignment(
            assignment_id=801,
            title="Networking",
            deadline=date(2026, 12, 15),
            estimated_hours=2.0,
            priority=1
        )

        assignment2 = Assignment(
            assignment_id=802,
            title="Cybersecurity",
            deadline=date(2026, 12, 16),
            estimated_hours=2.0,
            priority=2
        )

        plan = StudyPlan(student=student)

        plan.items.append(
            PlanItem(
                assignment=assignment1,
                scheduled_slot="Monday 14:00-16:00",
                planned_hours=2.0
            )
        )

        plan.items.append(
            PlanItem(
                assignment=assignment2,
                scheduled_slot="Monday 15:00-17:00",
                planned_hours=2.0
            )
        )

        reflection_agent = ReflectionAgent(PlanningPolicy())

        result = reflection_agent.review(
            [assignment1, assignment2],
            plan
        )

        self.assertFalse(result.accepted)

        self.assertTrue(
            any("Scheduling conflict" in issue
                for issue in result.issues)
        )
class TestSafeCoordination(unittest.TestCase):

    def setUp(self):

        # Create a temporary database for testing.
        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = Path(
            self.temp_dir.name
        ) / "test.db"

        initialize_database(self.database_path)

        self.repository = SQLiteStudyRepository(
            self.database_path
        )

        self.memory = SQLiteMemoryStore(
            self.database_path
        )

        self.policy = PlanningPolicy()

        self.planner = Planner(policy=self.policy)

        # Deliberately request conflicting calendar slots.
        self.calendar = FakeCalendarAdapter(
            schedule_conflict=True
        )

        self.orchestrator = StudyPlanningOrchestrator(
            planner=self.planner,
            calendar=self.calendar,
            memory=self.memory,
            repository=self.repository
        )

        self.planning_agent = PlanningAgent(
            self.orchestrator
        )

        self.reflection_agent = ReflectionAgent(
            self.policy
        )

        self.coordinator = AgentCoordinator(
            self.planning_agent,
            self.reflection_agent,
            self.memory
        )

        self.student = Student(
            student_id=1,
            name="Test Student"
        )

        self.assignments = [
            Assignment(
                assignment_id=901,
                title="Networking",
                deadline=date(2026, 12, 15),
                estimated_hours=2.0,
                priority=1
            ),

            Assignment(
                assignment_id=902,
                title="Cybersecurity",
                deadline=date(2026, 12, 16),
                estimated_hours=2.0,
                priority=2
            )
        ]

    def tearDown(self):
        self.temp_dir.cleanup()

    # Verify that a rejected plan is not returned.
    def test_coordinator_withholds_rejected_plan(self):

        result = self.coordinator.run(
            self.student,
            self.assignments
        )

        self.assertIsNone(result)

        self.assertEqual(
            self.orchestrator.state,
            AgentState.REJECTED
        )

    # Verify that SQLite preserves rejection evidence.
    def test_database_preserves_rejection(self):

        self.coordinator.run(
            self.student,
            self.assignments
        )

        connection = sqlite3.connect(
            self.database_path
        )

        try:
            status = connection.execute(
                "SELECT status FROM planning_requests"
            ).fetchone()[0]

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

            self.assertEqual(status, "Rejected")
            self.assertEqual(plan_count, 0)
            self.assertEqual(item_count, 0)
            self.assertGreater(rejection_count, 0)

        finally:
            connection.close()

            
if __name__ == "__main__":
    unittest.main()