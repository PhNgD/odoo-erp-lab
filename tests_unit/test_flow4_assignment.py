
import unittest
from datetime import date, timedelta

from services.flow4_assignment import (
    Employee,
    Lead,
    Activity,
    RoundRobinAssigner,
    PriorityBasedAssigner,
    is_overdue,
)


class TestFlow4Assignment(unittest.TestCase):

    def setUp(self):
        self.employees = [
            Employee(1, "Nhan vien A"),
            Employee(2, "Nhan vien B"),
        ]

    def test_round_robin_multiple_leads(self):
        """Phân công xoay vòng qua nhiều Lead."""
        leads = [
            Lead(101),
            Lead(102),
            Lead(103),
            Lead(104),
        ]

        assigner = RoundRobinAssigner()
        result = assigner.assign(leads, self.employees)

        self.assertEqual(
            [item.employee_id for item in result],
            [1, 2, 1, 2]
        )

    def test_round_robin_continues_between_calls(self):
        """Vòng xoay được giữ giữa hai lần gọi."""
        assigner = RoundRobinAssigner()

        first = assigner.assign(
            [Lead(101)], self.employees
        )
        second = assigner.assign(
            [Lead(102)], self.employees
        )

        self.assertEqual(first[0].employee_id, 1)
        self.assertEqual(second[0].employee_id, 2)

    def test_empty_employee_list(self):
        """Không phân công nếu danh sách nhân viên rỗng."""
        assigner = RoundRobinAssigner()

        with self.assertRaises(ValueError):
            assigner.assign([Lead(101)], [])

    def test_inactive_employee_is_skipped(self):
        """Không giao Lead cho nhân viên đã ngừng hoạt động."""
        employees = [
            Employee(1, "Nhan vien A", active=False),
            Employee(2, "Nhan vien B", active=True),
        ]

        assigner = RoundRobinAssigner()
        result = assigner.assign(
            [Lead(101), Lead(102)], employees
        )

        self.assertEqual(
            [item.employee_id for item in result],
            [2, 2]
        )

    def test_high_priority_is_assigned_first(self):
        """Lead High được xử lý trước Lead Normal và Low."""
        leads = [
            Lead(101, "Low"),
            Lead(102, "High"),
            Lead(103, "Normal"),
        ]

        assigner = PriorityBasedAssigner()
        result = assigner.assign(leads, self.employees)

        self.assertEqual(
            [item.lead_id for item in result],
            [102, 103, 101]
        )

    def test_deadline_today_is_not_overdue(self):
        """Deadline bằng hôm nay không bị tính quá hạn."""
        today = date(2026, 12, 27)

        activity = Activity(
            activity_id=1,
            date_deadline=today,
            is_done=False
        )

        self.assertFalse(is_overdue(activity, today))

    def test_deadline_yesterday_is_overdue(self):
        """Deadline trước hôm nay một ngày là quá hạn."""
        today = date(2026, 12, 27)

        activity = Activity(
            activity_id=2,
            date_deadline=today - timedelta(days=1),
            is_done=False
        )

        self.assertTrue(is_overdue(activity, today))

    def test_completed_activity_is_not_overdue(self):
        """Activity đã hoàn thành không bị cảnh báo."""
        today = date(2026, 12, 27)

        activity = Activity(
            activity_id=3,
            date_deadline=today - timedelta(days=2),
            is_done=True
        )

        self.assertFalse(is_overdue(activity, today))

    def test_empty_leads_returns_empty_result(self):
        """Danh sách Lead rỗng không tạo kết quả phân công."""
        assigner = RoundRobinAssigner()

        result = assigner.assign([], self.employees)

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()

