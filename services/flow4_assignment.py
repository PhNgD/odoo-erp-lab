from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Sequence


@dataclass(frozen=True)
class Employee:
    """Thông tin nhân viên có thể nhận Lead."""
    employee_id: int
    name: str
    active: bool = True


@dataclass(frozen=True)
class Lead:
    """Thông tin tối thiểu cần cho logic phân công."""
    lead_id: int
    priority: str = "Normal"


@dataclass(frozen=True)
class Assignment:
    """Kết quả phân công một Lead cho một nhân viên."""
    lead_id: int
    employee_id: int


@dataclass(frozen=True)
class Activity:
    """Thông tin cần thiết để kiểm tra hạn hoạt động."""
    activity_id: int
    date_deadline: date
    is_done: bool = False


class BaseAssignmentStrategy(ABC):
    """Lớp cơ sở cho các chiến lược phân công."""

    def _get_available_employees(
        self, employees: Sequence[Employee]
    ) -> list[Employee]:
        """Chỉ lấy nhân viên đang hoạt động."""
        available = [employee for employee in employees
                     if employee.active]

        if not available:
            raise ValueError(
                "Không có nhân viên phù hợp để nhận Lead."
            )

        return available

    @abstractmethod
    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee]
    ) -> list[Assignment]:
        """Phân công danh sách Lead cho nhân viên."""
        raise NotImplementedError


class RoundRobinAssigner(BaseAssignmentStrategy):
    """
    Phân công xoay vòng.

    Ví dụ:
    3 Lead, 2 nhân viên:
    Lead 1 -> Nhân viên A
    Lead 2 -> Nhân viên B
    Lead 3 -> Nhân viên A
    """

    def __init__(self):
        self._current_index = 0

    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee]
    ) -> list[Assignment]:

        if not leads:
            return []

        available = self._get_available_employees(employees)
        results = []

        for lead in leads:
            employee = available[
                self._current_index % len(available)
            ]

            results.append(
                Assignment(
                    lead_id=lead.lead_id,
                    employee_id=employee.employee_id
                )
            )

            self._current_index += 1

        return results


class PriorityBasedAssigner(BaseAssignmentStrategy):
    """
    Ưu tiên phân công Lead có mức độ ưu tiên cao trước.

    Thứ tự:
    High -> Normal -> Low

    Nếu cùng mức ưu tiên thì giữ thứ tự ban đầu.
    Việc chia nhân viên vẫn thực hiện theo vòng xoay.
    """

    PRIORITY_ORDER = {
        "high": 0,
        "normal": 1,
        "low": 2,
    }

    def __init__(self):
        self._current_index = 0

    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee]
    ) -> list[Assignment]:

        if not leads:
            return []

        available = self._get_available_employees(employees)

        sorted_leads = sorted(
            leads,
            key=lambda lead: self.PRIORITY_ORDER.get(
                lead.priority.lower(), 3
            )
        )

        results = []

        for lead in sorted_leads:
            employee = available[
                self._current_index % len(available)
            ]

            results.append(
                Assignment(
                    lead_id=lead.lead_id,
                    employee_id=employee.employee_id
                )
            )

            self._current_index += 1

        return results


def is_overdue(activity: Activity, today: date | None = None) -> bool:
    """
    Kiểm tra hoạt động có bị quá hạn hay không.

    Quá hạn khi:
    - Activity chưa hoàn thành.
    - Ngày deadline nhỏ hơn ngày hiện tại.

    today=None giúp sử dụng ngày hiện tại khi chạy thật,
    đồng thời cho phép truyền ngày giả lập khi kiểm thử.
    """

    if today is None:
        today = date.today()

    return (
        not activity.is_done
        and activity.date_deadline < today
    )

