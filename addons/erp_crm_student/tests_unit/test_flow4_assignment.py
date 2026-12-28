import unittest
from datetime import date, datetime, timedelta

from services.constants import PriorityTier
from services.flow4_assignment import (
    Activity,
    Assignment,
    Employee,
    Lead,
    PriorityBasedAssigner,
    RoundRobinAssigner,
    is_overdue,
)

TODAY = date(2026, 12, 27)


def pairs(result):
    return [(item.lead_id, item.employee_id) for item in result]


class TestFlow4Assignment(unittest.TestCase):
    def setUp(self) -> None:
        self.employees = [Employee(1, "Nhan vien A"), Employee(2, "Nhan vien B")]

    def test_round_robin_multiple_leads(self):
        result = RoundRobinAssigner().assign(
            [Lead(101), Lead(102), Lead(103), Lead(104)], self.employees
        )
        self.assertEqual(pairs(result), [(101, 1), (102, 2), (103, 1), (104, 2)])

    def test_round_robin_continues_between_calls(self):
        assigner = RoundRobinAssigner()
        first = assigner.assign([Lead(101)], self.employees)
        second = assigner.assign([Lead(102)], self.employees)
        self.assertEqual(pairs(first + second), [(101, 1), (102, 2)])

    def test_inactive_employee_is_skipped(self):
        employees = [Employee(1, "A", active=False), Employee(2, "B")]
        result = RoundRobinAssigner().assign([Lead(101), Lead(102)], employees)
        self.assertEqual(pairs(result), [(101, 2), (102, 2)])

    def test_no_available_employee_raises(self):
        for assigner in (RoundRobinAssigner(), PriorityBasedAssigner()):
            for employees in ([], [Employee(1, "A", active=False)]):
                with self.subTest(assigner=type(assigner).__name__, employees=employees):
                    with self.assertRaises(ValueError):
                        assigner.assign([Lead(101)], employees)

    def test_empty_leads_returns_empty(self):
        for assigner in (RoundRobinAssigner(), PriorityBasedAssigner()):
            with self.subTest(assigner=type(assigner).__name__):
                self.assertEqual(assigner.assign([], self.employees), [])

    def test_priority_high_medium_low_order(self):
        leads = [Lead(101, "low"), Lead(102, "medium"), Lead(103, "high")]
        result = PriorityBasedAssigner().assign(leads, self.employees)
        self.assertEqual(pairs(result), [(103, 1), (102, 2), (101, 1)])

    def test_priority_same_tier_keeps_order(self):
        leads = [Lead(302, " HIGH "), Lead(301, "high"), Lead(303, None)]
        result = PriorityBasedAssigner().assign(leads, self.employees)
        self.assertEqual(
            result, [Assignment(302, 1), Assignment(301, 2), Assignment(303, 1)]
        )

    def test_priority_continues_between_calls(self):
        assigner = PriorityBasedAssigner()
        first = assigner.assign([Lead(401, "high")], self.employees)
        second = assigner.assign([Lead(402, "low")], self.employees)
        self.assertEqual(pairs(first + second), [(401, 1), (402, 2)])

    def test_priority_accepts_priority_tier(self):
        leads = [Lead(501, PriorityTier.LOW), Lead(502, PriorityTier.HIGH)]
        result = PriorityBasedAssigner().assign(leads, self.employees)
        self.assertEqual(pairs(result), [(502, 1), (501, 2)])

    def test_invalid_id_raises(self):
        for bad_id in (0, -1, True):
            with self.subTest(bad_id=bad_id):
                with self.assertRaises(ValueError):
                    Lead(bad_id)
                with self.assertRaises(ValueError):
                    Employee(bad_id, "A")

    def test_deadline_today_is_not_overdue(self):
        self.assertFalse(is_overdue(Activity(1, TODAY), TODAY))

    def test_deadline_yesterday_is_overdue(self):
        self.assertTrue(is_overdue(Activity(2, TODAY - timedelta(days=1)), TODAY))

    def test_completed_activity_is_not_overdue(self):
        activity = Activity(3, TODAY - timedelta(days=2), is_done=True)
        self.assertFalse(is_overdue(activity, TODAY))

    def test_future_none_and_datetime(self):
        self.assertFalse(is_overdue(None, TODAY))
        self.assertFalse(is_overdue(Activity(4, TODAY + timedelta(days=1)), TODAY))
        self.assertTrue(is_overdue(Activity(5, datetime(2026, 12, 26, 15, 30)), TODAY))


if __name__ == "__main__":
    unittest.main()
