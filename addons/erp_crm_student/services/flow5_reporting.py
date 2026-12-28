"""Flow 5 - Reporting OOP logic (Pipeline Funnel, Lost Reason, AI Calibration)."""

from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Tuple

try:
    from .constants import LeadStageCode, PriorityTier, UserRoleScope
except ImportError:  # pragma: no cover
    # Fallback nếu import trực tiếp khi chạy script rời
    class PriorityTier:
        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"

    class LeadStageCode:
        NEW = "new"
        QUALIFIED = "qualified"
        PROPOSAL = "proposal"
        WON = "won"
        LOST = "lost"

    class UserRoleScope:
        SALESPERSON = "salesperson"
        MANAGER = "manager"


VALID_ROLES = {UserRoleScope.SALESPERSON, UserRoleScope.MANAGER}
PRIORITY_RANK = {
    PriorityTier.LOW: 1,
    PriorityTier.MEDIUM: 2,
    PriorityTier.HIGH: 3,
}


def _to_date(value: Any) -> Optional[date]:
    """Chuẩn hóa date/datetime về date; trả về None nếu rỗng."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return None


def _is_positive_int(value: Any) -> bool:
    """Kiểm tra int dương thực sự (loại trừ bool vì bool là subclass của int)."""
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


@dataclass(frozen=True)
class ReportFilter:
    """Bộ lọc bất biến cho tất cả báo cáo Flow 5."""

    date_from: date
    date_to: date
    user_id: int
    role: str
    team_id: Optional[int] = None
    requested_user_id: Optional[int] = None
    scope_all_team: bool = False

    def validate(self) -> None:
        if isinstance(self.date_from, datetime) or isinstance(self.date_to, datetime):
            raise TypeError("date_from và date_to phải là kiểu date, không phải datetime.")
        if not isinstance(self.date_from, date) or not isinstance(self.date_to, date):
            raise TypeError("date_from và date_to phải là kiểu date.")
        if self.date_from > self.date_to:
            raise ValueError("date_from không được lớn hơn date_to.")
        if not _is_positive_int(self.user_id):
            raise ValueError("user_id phải là số nguyên dương (không nhận bool).")
        if self.team_id is not None and not _is_positive_int(self.team_id):
            raise ValueError("team_id phải là số nguyên dương hoặc None.")
        if self.requested_user_id is not None and not _is_positive_int(self.requested_user_id):
            raise ValueError("requested_user_id phải là số nguyên dương hoặc None.")
        if self.role not in VALID_ROLES:
            raise ValueError(f"role không hợp lệ: {self.role!r}. Chỉ chấp nhận {sorted(VALID_ROLES)}.")


class BaseReportGenerator(ABC):
    """Lớp cơ sở trừu tượng cho các báo cáo Flow 5."""

    def __init__(self, report_filter: ReportFilter) -> None:
        self.report_filter = report_filter
        self.report_filter.validate()

    def _validate_access(self) -> None:
        f = self.report_filter
        if f.role == UserRoleScope.SALESPERSON:
            if f.scope_all_team:
                raise PermissionError("Salesperson không được phép xem toàn team.")
            if f.requested_user_id is not None and f.requested_user_id != f.user_id:
                raise PermissionError("Salesperson chỉ được xem dữ liệu của chính mình.")
        elif f.role == UserRoleScope.MANAGER:
            # Khi scope_all_team=False và không chỉ định requested_user_id:
            # manager chỉ xem dữ liệu trong team_id của mình (hoặc chính mình nếu team_id=None).
            if not f.scope_all_team and f.team_id is None and f.requested_user_id not in (None, f.user_id):
                raise PermissionError("Manager chưa có team_id không thể lọc user khác khi scope_all_team=False.")

    def _filter_records(
        self,
        records: List[Dict[str, Any]],
        *,
        include_open: bool = False,
    ) -> List[Dict[str, Any]]:
        """Lọc bản ghi theo quyền truy cập và khoảng thời gian.

        - include_open=False: lọc theo closed_date (bỏ qua lead mở closed_date=None).
        - include_open=True: dùng closed_date nếu có, ngược lại dùng created_date cho lead đang mở.
        """
        self._validate_access()
        f = self.report_filter
        filtered: List[Dict[str, Any]] = []

        for r in records:
            closed_dt = _to_date(r.get("closed_date"))
            created_dt = _to_date(r.get("created_date"))

            if closed_dt is not None:
                ref_date = closed_dt
            elif include_open and created_dt is not None:
                ref_date = created_dt
            else:
                continue

            if not (f.date_from <= ref_date <= f.date_to):
                continue

            rec_user_id = r.get("user_id")
            rec_team_id = r.get("team_id")

            if f.role == UserRoleScope.SALESPERSON:
                if rec_user_id != f.user_id:
                    continue
            elif f.role == UserRoleScope.MANAGER:
                if not f.scope_all_team and f.team_id is not None and rec_team_id != f.team_id:
                    continue
                if f.requested_user_id is not None and rec_user_id != f.requested_user_id:
                    continue

            filtered.append(r)

        return filtered

    @abstractmethod
    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Sinh dữ liệu báo cáo từ danh sách bản ghi."""


class PipelineFunnelReport(BaseReportGenerator):
    """Báo cáo phễu chuyển đổi (hỗ trợ cả lead mở và đã đóng)."""

    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=True)
        total_leads = len(filtered)
        won_count = sum(1 for r in filtered if r.get("stage") == LeadStageCode.WON)
        lost_count = sum(1 for r in filtered if r.get("stage") == LeadStageCode.LOST)
        total_closed = won_count + lost_count

        win_rate = round((won_count / total_closed) * 100, 2) if total_closed > 0 else 0.0
        loss_rate = round((lost_count / total_closed) * 100, 2) if total_closed > 0 else 0.0
        conversion_rate = round((won_count / total_leads) * 100, 2) if total_leads > 0 else 0.0

        return {
            "total_leads": total_leads,
            "total_closed": total_closed,
            "won_count": won_count,
            "lost_count": lost_count,
            "open_count": total_leads - total_closed,
            "win_rate": win_rate,
            "loss_rate": loss_rate,
            "conversion_rate": conversion_rate,
        }


class LostReasonReport(BaseReportGenerator):
    """Báo cáo phân bố lý do mất cơ hội."""

    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=False)
        lost_records = [r for r in filtered if r.get("stage") == LeadStageCode.LOST]
        total_lost = len(lost_records)

        counter: Counter[str] = Counter()
        for r in lost_records:
            raw_reason = r.get("lost_reason")
            reason = raw_reason.strip() if isinstance(raw_reason, str) else ""
            if not reason:
                reason = "Chưa rõ lý do"
            counter[reason] += 1

        # Sắp xếp giảm dần theo số lượng, sau đó theo tên để kết quả ổn định
        sorted_items: List[Tuple[str, int]] = sorted(
            counter.most_common(),
            key=lambda item: (-item[1], item[0]),
        )

        distribution = [
            {
                "reason": reason,
                "count": count,
                "percentage": round((count / total_lost) * 100, 2) if total_lost > 0 else 0.0,
            }
            for reason, count in sorted_items
        ]

        return {
            "total_lost": total_lost,
            "distribution": distribution,
        }


class AICalibrationReport(BaseReportGenerator):
    """Báo cáo đối chiếu độ chính xác của ai_priority ('low' | 'medium' | 'high')."""

    def __init__(
        self,
        report_filter: ReportFilter,
        high_priority_threshold: str = PriorityTier.HIGH,
    ) -> None:
        super().__init__(report_filter)
        if high_priority_threshold not in PRIORITY_RANK:
            raise ValueError(
                f"high_priority_threshold không hợp lệ: {high_priority_threshold!r}."
            )
        self.high_priority_threshold = high_priority_threshold

    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=False)
        threshold_rank = PRIORITY_RANK[self.high_priority_threshold]

        tp = fp = tn = fn = 0
        for r in filtered:
            stage = r.get("stage")
            if stage not in (LeadStageCode.WON, LeadStageCode.LOST):
                continue

            raw_priority = r.get("ai_priority")
            if not isinstance(raw_priority, str):
                continue
            tier = raw_priority.strip().lower()
            if tier not in PRIORITY_RANK:
                continue

            predicted_positive = PRIORITY_RANK[tier] >= threshold_rank
            actual_positive = stage == LeadStageCode.WON

            if predicted_positive and actual_positive:
                tp += 1
            elif predicted_positive and not actual_positive:
                fp += 1
            elif not predicted_positive and not actual_positive:
                tn += 1
            else:
                fn += 1

        total = tp + fp + tn + fn
        accuracy = round(((tp + tn) / total) * 100, 2) if total > 0 else 0.0
        precision = round((tp / (tp + fp)) * 100, 2) if (tp + fp) > 0 else 0.0
        recall = round((tp / (tp + fn)) * 100, 2) if (tp + fn) > 0 else 0.0

        return {
            "threshold": self.high_priority_threshold,
            "total_evaluated": total,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
        }