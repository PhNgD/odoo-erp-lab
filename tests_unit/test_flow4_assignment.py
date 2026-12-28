import unittest
from datetime import date, datetime, timedelta

from services.flow4_assignment import (
    Activity,
    Assignment,
    Employee,
    Lead,
    PriorityBasedAssigner,
    RoundRobinAssigner,
    is_overdue,
)


class TestFlow4Assignment(unittest.TestCase):
    def setUp(self) -> None:
        self.employees = [
            Employee(1, "Nhan vien A"),
            Employee(2, "Nhan vien B"),
        ]

    def test_round_robin_multiple_leads(self) -> None:
        """Phân công xoay vòng qua nhiều Lead."""
        leads = [
            Lead(101),
            Lead(102),
            Lead(103),
            Lead(104),
        ]
        assigner = RoundRobinAssigner()
        result = assigner.assign(leads, self.employees)
        self.assertEqual([item.employee_id for item in result], [1, 2, 1, 2])

    def test_round_robin_continues_between_calls(self) -> None:
        """Vòng xoay được giữ giữa hai lần gọi."""
        assigner = RoundRobinAssigner()
        first = assigner.assign([Lead(101)], self.employees)
        second = assigner.assign([Lead(102)], self.employees)
        self.assertEqual(first[0].employee_id, 1)
        self.assertEqual(second[0].employee_id, 2)

    def test_round_robin_all_inactive_returns_none(self) -> None:
        """Toàn bộ nhân viên active=False trả về danh sách rỗng."""
        inactive_employees = [
            Employee(1, "Nhan vien A", active=False),
            Employee(2, "Nhan vien B", active=False),
        ]
        assigner = RoundRobinAssigner()
        self.assertEqual(assigner.assign([Lead(101), Lead(102)], inactive_employees), [])

    def test_empty_employee_list(self) -> None:
        """Không phân công nếu danh sách nhân viên rỗng."""
        assigner = RoundRobinAssigner()
        self.assertEqual(assigner.assign([Lead(101)], []), [])

    def test_priority_empty_and_all_inactive_returns_none(self) -> None:
        """Danh sách rỗng và toàn bộ nhân viên inactive đều trả về rỗng."""
        assigner = PriorityBasedAssigner()
        leads = [Lead(101, "High")]
        self.assertEqual(assigner.assign(leads, []), [])
        self.assertEqual(
            assigner.assign(leads, [Employee(1, "Nhan vien A", active=False)]),
            [],
        )

    def test_inactive_employee_is_skipped(self) -> None:
        """Không giao Lead cho nhân viên đã ngừng hoạt động."""
        employees = [
            Employee(1, "Nhan vien A", active=False),
            Employee(2, "Nhan vien B", active=True),
        ]
        assigner = RoundRobinAssigner()
        result = assigner.assign([Lead(101), Lead(102)], employees)
        self.assertEqual([item.employee_id for item in result], [2, 2])

    def test_high_priority_is_assigned_first(self) -> None:
        """Lead High được xử lý trước Lead Normal và Low."""
        leads = [
            Lead(101, "Low"),
            Lead(102, "High"),
            Lead(103, "Normal"),
]
        assigner = PriorityBasedAssigner()
        result = assigner.assign(leads, self.employees)
        self.assertEqual([item.lead_id for item in result], [102, 103, 101])

    def test_priority_medium_matches_constants_and_rotates(self) -> None:
        """Chuẩn hóa Medium/khoảng trắng khớp Normal và xoay vòng đúng."""
        leads = [
            Lead(201, "  MeDiUm "),
            Lead(202, "medium"),
            Lead(203, "NORMAL"),
        ]
        assigner = PriorityBasedAssigner()
        result = assigner.assign(leads, self.employees)
        self.assertEqual(
            result,
            [
                Assignment(lead_id=201, employee_id=1),
                Assignment(lead_id=202, employee_id=2),
                Assignment(lead_id=203, employee_id=1),
            ],
        )

    def test_stable_order_same_priority_and_service_dedup(self) -> None:
        """Giữ thứ tự cùng hạng và kiểm tra không tạo bản ghi trùng khi lọc theo cặp (lead_id, employee_id)."""
        leads = [
            Lead(301, "High"),
            Lead(302, "High"),
            Lead(301, "High"),
        ]
        assigner = PriorityBasedAssigner()
        raw_results = assigner.assign(leads, [Employee(1, "Nhan vien A", active=True)])

        deduped: list[Assignment] = []
        seen: set[tuple[int, int]] = set()
        for item in raw_results:
            key = (item.lead_id, item.employee_id)
            if key not in seen:
                seen.add(key)
                deduped.append(item)

        self.assertEqual([item.lead_id for item in raw_results], [301, 302, 301])
        self.assertEqual(
            deduped,
            [
                Assignment(lead_id=301, employee_id=1),
                Assignment(lead_id=302, employee_id=1),
            ],
        )

    def test_deadline_today_is_not_overdue(self) -> None:
        """Deadline bằng hôm nay không bị tính quá hạn."""
        today = date(2026, 12, 27)
        activity = Activity(activity_id=1, date_deadline=today, is_done=False)
        self.assertFalse(is_overdue(activity, today))

    def test_deadline_yesterday_is_overdue(self) -> None:
        """Deadline trước hôm nay một ngày là quá hạn."""
        today = date(2026, 12, 27)
        activity = Activity(
            activity_id=2,
            date_deadline=today - timedelta(days=1),
            is_done=False,
        )
        self.assertTrue(is_overdue(activity, today))

    def test_completed_activity_is_not_overdue(self) -> None:
        """Activity đã hoàn thành không bị cảnh báo."""
        today = date(2026, 12, 27)
        activity = Activity(
            activity_id=3,
            date_deadline=today - timedelta(days=2),
            is_done=True,
        )
        self.assertFalse(is_overdue(activity, today))

    def test_is_overdue_boundaries_and_guards(self) -> None:
        """Kiểm tra biên deadline > today, None và datetime."""
today = date(2026, 12, 27)
        future_activity = Activity(
            activity_id=4,
            date_deadline=today + timedelta(days=1),
            is_done=False,
        )
        dt_overdue = Activity(
            activity_id=5,
            date_deadline=datetime(2026, 12, 26, 15, 30),
            is_done=False,
        )
        self.assertFalse(is_overdue(None, today))
        self.assertFalse(is_overdue(future_activity, today))
        self.assertTrue(is_overdue(dt_overdue, today))

    def test_empty_leads_returns_empty_result(self) -> None:
        """Danh sách Lead rỗng không tạo kết quả phân công."""
        assigner = RoundRobinAssigner()
        result = assigner.assign([], self.employees)
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
