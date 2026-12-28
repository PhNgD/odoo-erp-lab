"""Flow 5 - Reporting & Analytics (KAN-16)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Dict, Iterable, List, Optional, Tuple

try:
    from services.constants import PriorityTier, Stage
except ImportError:
    class Stage:  # type: ignore[no-redef]
        NEW = "new"
        QUALIFIED = "qualified"
        PROPOSITION = "proposition"
        WON = "won"
        LOST = "lost"

    class PriorityTier:  # type: ignore[no-redef]
        LOW = "low"
        MEDIUM = "medium"
        HIGH = "high"


PRIORITY_ORDER: Dict[str, int] = {
    PriorityTier.LOW: 1,
    PriorityTier.MEDIUM: 2,
    PriorityTier.HIGH: 3,
}

# Hỗ trợ tương thích ngược nếu dữ liệu cũ lưu ai_priority dạng số nguyên 1/2/3
LEGACY_PRIORITY_MAP: Dict[int, str] = {
    1: PriorityTier.LOW,
    2: PriorityTier.MEDIUM,
    3: PriorityTier.HIGH,
}


def _parse_date(value: Any) -> Optional[date]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        raw = value.strip()
        if not raw:
            return None
        return date.fromisoformat(raw[:10])
    raise ValueError(f"Unsupported date value: {value!r}")


def _validate_positive_int(value: Any, field_name: str) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} must be a positive integer or None.")


def _normalize_priority(value: Any) -> str:
    if isinstance(value, bool) or value is None:
        return PriorityTier.LOW
    if isinstance(value, int):
        return LEGACY_PRIORITY_MAP.get(value, PriorityTier.LOW)
    normalized = str(value).strip().lower()
    if normalized in PRIORITY_ORDER:
        return normalized
    return PriorityTier.LOW


@dataclass
class ReportFilter:
    """Bộ lọc báo cáo Flow 5.

    Quy ước quyền:
    - role="salesperson": chỉ xem dữ liệu của chính user_id, không được dùng
      scope_all_team=True hoặc requested_user_id khác user_id.
    - role="manager":
        * Nếu scope_all_team=True và team_id=None: xem toàn bộ dữ liệu mọi team/user.
        * Nếu team_id được truyền (bất kể scope_all_team): lọc theo team_id đó.
        * Nếu scope_all_team=False và team_id=None và requested_user_id=None:
          chỉ xem bản ghi của chính manager (rec_user_id == user_id).
    """

    date_from: Optional[date] = None
    date_to: Optional[date] = None
    user_id: Optional[int] = None
    role: str = "salesperson"
    team_id: Optional[int] = None
    requested_user_id: Optional[int] = None
    scope_all_team: bool = False

    def validate(self) -> None:
        self.date_from = _parse_date(self.date_from)
        self.date_to = _parse_date(self.date_to)
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from cannot be after date_to.")

        _validate_positive_int(self.user_id, "user_id")
        _validate_positive_int(self.team_id, "team_id")
        _validate_positive_int(self.requested_user_id, "requested_user_id")

        if self.role not in {"salesperson", "manager"}:
            raise ValueError(f"Unsupported role: {self.role!r}")

        if not isinstance(self.scope_all_team, bool):
            raise ValueError("scope_all_team must be a boolean.")


class BaseReportGenerator(ABC):
    """Lớp cơ sở trừu tượng cho các báo cáo Flow 5."""

    def __init__(self, report_filter: ReportFilter) -> None:
        self.report_filter = report_filter
        self.report_filter.validate()
        self._validate_access()

    def _validate_access(self) -> None:
        f = self.report_filter
        if f.role == "salesperson":
            if f.scope_all_team:
                raise PermissionError("Salesperson cannot access all-team scope.")
            if f.requested_user_id is not None and f.requested_user_id != f.user_id:
                raise PermissionError("Salesperson cannot query another user's report.")

    def _filter_records(
        self,
        records: Iterable[Dict[str, Any]],
        include_open: bool = False,
    ) -> List[Dict[str, Any]]:
        f = self.report_filter
        filtered: List[Dict[str, Any]] = []

        for rec in records:
            stage = str(rec.get("stage", "")).strip().lower()
            if not include_open and stage not in {Stage.WON, Stage.LOST}:
                continue

            rec_date = _parse_date(rec.get("date_closed") or rec.get("created_at"))
            if f.date_from and (rec_date is None or rec_date < f.date_from):
                continue
            if f.date_to and (rec_date is None or rec_date > f.date_to):
                continue

            rec_user_id = rec.get("user_id")
            rec_team_id = rec.get("team_id")

            if f.role == "salesperson":
                if rec_user_id != f.user_id:
                    continue
            else:
                if f.requested_user_id is not None:
                    if rec_user_id != f.requested_user_id:
                        continue
                elif f.team_id is not None:
                    if rec_team_id != f.team_id:
                        continue
                elif not f.scope_all_team and f.team_id is None and rec_user_id != f.user_id:
                    continue

            filtered.append(rec)

        return filtered

    @abstractmethod
    def generate(self, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        """Sinh báo cáo từ danh sách bản ghi đầu vào."""


class PipelineFunnelReport(BaseReportGenerator):
    """Báo cáo phễu chuyển đổi cơ hội theo từng Stage."""

    STAGES: Tuple[str, ...] = (
        Stage.NEW,
        Stage.QUALIFIED,
        Stage.PROPOSITION,
        Stage.WON,
        Stage.LOST,
    )

    def generate(self, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=True)
        counts = {stage: 0 for stage in self.STAGES}
        total_revenue = 0.0

        for rec in filtered:
            stage = str(rec.get("stage", "")).strip().lower()
            if stage in counts:
                counts[stage] += 1
            if stage == Stage.WON:
                total_revenue += float(rec.get("expected_revenue") or 0.0)

        total = len(filtered)
        won = counts[Stage.WON]
        win_rate = round((won / total) * 100.0, 2) if total else 0.0

        return {
            "report_type": "pipeline_funnel",
            "total": total,
            "stages": counts,
            "won_count": won,
            "win_rate": win_rate,
            "total_won_revenue": round(total_revenue, 2),
        }


class LostReasonReport(BaseReportGenerator):
    """Báo cáo phân tích lý do mất cơ hội."""

    def generate(self, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=False)
        reasons: Dict[str, int] = {}
        lost_total = 0

        for rec in filtered:
            if str(rec.get("stage", "")).strip().lower() != Stage.LOST:
                continue
            lost_total += 1
            reason = str(rec.get("lost_reason") or "Unspecified").strip() or "Unspecified"
            reasons[reason] = reasons.get(reason, 0) + 1

        breakdown = {
            reason: {
                "count": count,
                "share_pct": round((count / lost_total) * 100.0, 2) if lost_total else 0.0,
            }
            for reason, count in reasons.items()
        }

        return {
            "report_type": "lost_reason",
            "total_lost": lost_total,
            "reasons": breakdown,
        }


class AICalibrationReport(BaseReportGenerator):
    """Báo cáo hiệu chuẩn độ chính xác ưu tiên AI so với kết quả Won/Lost thực tế."""

    def __init__(
        self,
        report_filter: ReportFilter,
        high_priority_threshold: str = PriorityTier.HIGH,
    ) -> None:
        super().__init__(report_filter)
        normalized = str(high_priority_threshold).strip().lower()
        if normalized not in PRIORITY_ORDER:
            raise ValueError(
                f"Invalid high_priority_threshold: {high_priority_threshold!r}. "
                f"Expected one of: {', '.join(PRIORITY_ORDER.keys())}."
            )
        self.high_priority_threshold = normalized

    def generate(self, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records, include_open=False)
        threshold_rank = PRIORITY_ORDER[self.high_priority_threshold]

        tp = fp = tn = fn = 0
        for rec in filtered:
            stage = str(rec.get("stage", "")).strip().lower()
            actual_won = stage == Stage.WON
            pred_tier = _normalize_priority(rec.get("ai_priority"))
            pred_high = PRIORITY_ORDER[pred_tier] >= threshold_rank

            if pred_high and actual_won:
                tp += 1
            elif pred_high and not actual_won:
                fp += 1
            elif not pred_high and actual_won:
                fn += 1
            else:
                tn += 1

        total = tp + fp + tn + fn
        accuracy = round(((tp + tn) / total) * 100.0, 2) if total else 0.0
        precision = round((tp / (tp + fp)) * 100.0, 2) if (tp + fp) else 0.0
        recall = round((tp / (tp + fn)) * 100.0, 2) if (tp + fn) else 0.0

        return {
            "report_type": "ai_calibration",
            "threshold": self.high_priority_threshold,
            "total": total,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
        }