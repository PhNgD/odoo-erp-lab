from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from typing import Sequence

PRIORITY_HIGH = "high"
PRIORITY_MEDIUM = "normal"
PRIORITY_LOW = "low"


def _normalize_priority(value: str | None) -> str:
    if not value:
        return PRIORITY_MEDIUM
    normalized = value.strip().lower()
    if normalized in {"medium", "med"}:
        return PRIORITY_MEDIUM
    return normalized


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

    def _get_available_employees(self, employees: Sequence[Employee]) -> list[Employee]:
        """Chỉ lấy nhân viên đang hoạt động."""
        return [emp for emp in employees if emp.active]

    @abstractmethod
    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee],
    ) -> list[Assignment]:
        """Phân công danh sách Lead cho nhân viên."""
        raise NotImplementedError


class RoundRobinAssigner(BaseAssignmentStrategy):
    """Phân công xoay vòng."""

    def __init__(self) -> None:
        self._current_index = 0

    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee],
    ) -> list[Assignment]:
        if not leads:
            return []

        available = self._get_available_employees(employees)
        if not available:
            return []

        results: list[Assignment] = []
        for lead in leads:
            employee = available[self._current_index % len(available)]
            results.append(
                Assignment(
                    lead_id=lead.lead_id,
                    employee_id=employee.employee_id,
                )
            )
            self._current_index = (self._current_index + 1) % len(available)

        return results


class PriorityBasedAssigner(BaseAssignmentStrategy):
    """Ưu tiên phân công Lead có mức độ ưu tiên cao trước."""

    PRIORITY_ORDER = {
        PRIORITY_HIGH: 0,
        PRIORITY_MEDIUM: 1,
        PRIORITY_LOW: 2,
    }

    def __init__(self) -> None:
        self._current_index = 0

    def assign(
        self,
        leads: Sequence[Lead],
        employees: Sequence[Employee],
    ) -> list[Assignment]:
        if not leads:
            return []
available = self._get_available_employees(employees)
        if not available:
            return []

        sorted_leads = sorted(
            leads,
            key=lambda lead: self.PRIORITY_ORDER.get(_normalize_priority(lead.priority), 3),
        )

        results: list[Assignment] = []
        for lead in sorted_leads:
            employee = available[self._current_index % len(available)]
            results.append(
                Assignment(
                    lead_id=lead.lead_id,
                    employee_id=employee.employee_id,
                )
            )
            self._current_index = (self._current_index + 1) % len(available)

        return results


def is_overdue(activity: Activity | None, today: date | None = None) -> bool:
    """Kiểm tra hoạt động có bị quá hạn hay không."""
    if activity is None or activity.is_done:
        return False

    ref_date = date.today() if today is None else today
    if isinstance(ref_date, datetime):
        ref_date = ref_date.date()

    deadline = activity.date_deadline
    if isinstance(deadline, datetime):
        deadline = deadline.date()

    if not isinstance(deadline, date) or not isinstance(ref_date, date):
        return False

    return deadline < ref_date
