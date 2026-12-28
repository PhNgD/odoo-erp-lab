from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from typing import Sequence

from .constants import PriorityTier


def _tier_value(tier) -> str:
    """Lấy giá trị chuỗi, dùng được cho cả Enum lẫn hằng số chuỗi."""
    return str(getattr(tier, "value", tier)).lower()


PRIORITY_HIGH = _tier_value(PriorityTier.HIGH)
PRIORITY_MEDIUM = _tier_value(PriorityTier.MEDIUM)
PRIORITY_LOW = _tier_value(PriorityTier.LOW)


def _normalize_priority(value) -> str:
    value = getattr(value, "value", value)  # nhận cả PriorityTier từ Flow 3
    if not isinstance(value, str) or not value.strip():
        return PRIORITY_MEDIUM
    return value.strip().lower()


def _check_id(value, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} phải là số nguyên dương")


@dataclass(frozen=True)
class Employee:
    """Thông tin nhân viên có thể nhận Lead."""

    employee_id: int
    name: str
    active: bool = True

    def __post_init__(self) -> None:
        _check_id(self.employee_id, "employee_id")


@dataclass(frozen=True)
class Lead:
    """Thông tin tối thiểu cần cho logic phân công."""

    lead_id: int
    priority: str = PRIORITY_MEDIUM

    def __post_init__(self) -> None:
        _check_id(self.lead_id, "lead_id")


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
    """Lớp cơ sở: xoay vòng nhân viên, lớp con quyết định thứ tự Lead."""

    def __init__(self) -> None:
        self._current_index = 0

    def _get_available_employees(self, employees: Sequence[Employee]) -> list[Employee]:
        return [emp for emp in employees if emp.active]

    @abstractmethod
    def _order_leads(self, leads: Sequence[Lead]) -> list[Lead]:
        """Trả về Lead theo thứ tự cần phân công."""

    def assign(
        self, leads: Sequence[Lead], employees: Sequence[Employee]
    ) -> list[Assignment]:
        if not leads:
            return []
        available = self._get_available_employees(employees)
        if not available:
            raise ValueError("Không có nhân viên đủ điều kiện nhận Lead")

        results: list[Assignment] = []
        for lead in self._order_leads(leads):
            employee = available[self._current_index % len(available)]
            results.append(Assignment(lead.lead_id, employee.employee_id))
            self._current_index = (self._current_index + 1) % len(available)
        return results


class RoundRobinAssigner(BaseAssignmentStrategy):
    """Phân công xoay vòng theo thứ tự nhận."""

    def _order_leads(self, leads: Sequence[Lead]) -> list[Lead]:
        return list(leads)


class PriorityBasedAssigner(BaseAssignmentStrategy):
    """Phân công Lead ưu tiên cao trước, cùng hạng giữ nguyên thứ tự."""

    PRIORITY_ORDER = {PRIORITY_HIGH: 0, PRIORITY_MEDIUM: 1, PRIORITY_LOW: 2}

    def _order_leads(self, leads: Sequence[Lead]) -> list[Lead]:
        return sorted(
            leads,
            key=lambda lead: self.PRIORITY_ORDER.get(
                _normalize_priority(lead.priority), len(self.PRIORITY_ORDER)
            ),
        )


def is_overdue(activity: Activity | None, today: date | None = None) -> bool:
    """Quá hạn khi chưa hoàn thành và deadline nhỏ hơn hôm nay."""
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
