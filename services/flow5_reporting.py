from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, List, Optional


@dataclass
class ReportFilter:
    date_from: date
    date_to: date
    team_id: Optional[int]
    user_id: int
    role: str  # "salesperson" hoặc "manager"
    requested_user_id: Optional[int] = None
    scope_all_team: bool = False

    def validate(self) -> None:
        if self.date_from > self.date_to:
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        if self.role not in ("salesperson", "manager"):
            raise ValueError(f"Vai trò không hợp lệ: {self.role}")


class BaseReportGenerator(ABC):
    def __init__(self, report_filter: ReportFilter) -> None:
        self.report_filter = report_filter

    def _validate_access(self) -> None:
        f = self.report_filter
        f.validate()
        if f.role == "salesperson":
            if f.scope_all_team:
                raise PermissionError("Nhân viên sales không có quyền xem toàn đội.")
            if f.requested_user_id is not None and f.requested_user_id != f.user_id:
                raise PermissionError("Nhân viên sales không có quyền xem người khác.")

    def _filter_records(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self._validate_access()
        f = self.report_filter
        result = []
        for rec in records:
            rec_date = rec.get("closed_date")
            if rec_date is None or not (f.date_from <= rec_date <= f.date_to):
                continue
            if f.team_id is not None and rec.get("team_id") != f.team_id:
                continue
            if f.role == "salesperson" and rec.get("owner_id") != f.user_id:
                continue
            if f.role == "manager" and f.requested_user_id is not None:
                if rec.get("owner_id") != f.requested_user_id:
                    continue
            result.append(rec)
        return result

    @abstractmethod
    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        pass


class PipelineFunnelReport(BaseReportGenerator):
    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records)
        total_leads = len(filtered)
        won = sum(1 for r in filtered if r.get("stage") == "won")
        lost = sum(1 for r in filtered if r.get("stage") == "lost")
        closed = won + lost
        return {
            "report_type": "pipeline_funnel",
            "total_leads": total_leads,
            "won_count": won,
            "lost_count": lost,
            "win_rate": round((won / closed) * 100, 2) if closed > 0 else 0.0,
            "loss_rate": round((lost / closed) * 100, 2) if closed > 0 else 0.0,
            "conversion_rate": round((won / total_leads) * 100, 2) if total_leads > 0 else 0.0,
        }


class LostReasonReport(BaseReportGenerator):
    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records)
        lost_recs = [r for r in filtered if r.get("stage") == "lost"]
        total_lost = len(lost_recs)
        counts = Counter(r.get("lost_reason") or "Chưa rõ lý do" for r in lost_recs)
        dist = [
            {
                "reason": reason,
                "count": count,
                "percentage": round((count / total_lost) * 100, 2) if total_lost > 0 else 0.0,
            }
            for reason, count in counts.items()
        ]
        return {"report_type": "lost_reason", "total_lost": total_lost, "distribution": dist}


class AICalibrationReport(BaseReportGenerator):
    def __init__(self, report_filter: ReportFilter, high_priority_threshold: int = 2) -> None:
        super().__init__(report_filter)
        self.high_priority_threshold = high_priority_threshold

    def generate(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        filtered = self._filter_records(records)
        closed = [r for r in filtered if r.get("stage") in ("won", "lost") and r.get("ai_priority") is not None]
        total = len(closed)
        matched = sum(
            1 for r in closed
            if (int(r["ai_priority"]) >= self.high_priority_threshold) == (r["stage"] == "won")
        )
        return {
            "report_type": "ai_calibration",
            "total_evaluated": total,
            "matched_count": matched,
            "accuracy_rate": round((matched / total) * 100, 2) if total > 0 else 0.0,
        }