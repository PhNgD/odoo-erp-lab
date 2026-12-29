# -*- coding: utf-8 -*-
"""Model erp.report.snapshot (bảng erp_report_snapshot / kho dữ liệu D8) - Flow 5.

Ánh xạ Use Case & UML (KAN-16 / Tuần 5):
- UC1 (Salesperson): Chỉ xem dữ liệu của chính mình (chặn scope_all_team=True
  hoặc requested_user_id khác current_user_id).
- UC2 (Sales Manager): Xem theo team_id, requested_user_id hoặc toàn đội.
- UC3 / UC4 / UC5: Gọi PipelineFunnelReport, LostReasonReport,
  AICalibrationReport từ services/flow5_reporting.py.
- UC6 / UC7: Validate bộ lọc và kiểm soát truy cập ở phía server/ORM.

Luồng DFD P5:
- CHỈ ĐỌC từ:
    * D1: crm.lead
    * D4: erp_duplicate_alert (model erp.duplicate.alert)
    * D5: erp_lead_score_log (model erp.lead.score.log)
    * D6: mail.activity
- GHI bản chụp báo cáo JSON vào:
    * D8: erp_report_snapshot (model erp.report.snapshot)
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError

from ..services.constants import PriorityTier
from ..services.flow5_reporting import (
    AICalibrationReport,
    LostReasonReport,
    PipelineFunnelReport,
    ReportFilter,
)


class ErpReportSnapshot(models.Model):
    _name = "erp.report.snapshot"
    _table = "erp_report_snapshot"
    _description = "Flow 5 KPI Report Snapshot (D8)"
    _order = "create_date desc, id desc"

    name = fields.Char(
        string="Tên bản chụp",
        compute="_compute_name",
        store=True,
    )
    report_type = fields.Selection(
        selection=[
            ("pipeline_funnel", "Pipeline Funnel"),
            ("lost_reason", "Lost Reason"),
            ("ai_calibration", "AI Calibration"),
        ],
        string="Loại báo cáo",
        required=True,
        default="pipeline_funnel",
    )
    date_from = fields.Date(string="Từ ngày", required=False)
    date_to = fields.Date(string="Đến ngày", required=False)
    team_id = fields.Many2one(
        comodel_name="crm.team",
        string="Đội kinh doanh (Team)",
        ondelete="set null",
        index=True,
    )
    created_by = fields.Many2one(
        comodel_name="res.users",
        string="Người tạo",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        index=True,
    )
    requested_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Nhân viên cần xem",
        ondelete="set null",
    )
    scope_all_team = fields.Boolean(
        string="Xem toàn đội (Manager)",
        default=False,
    )
    ai_threshold = fields.Selection(
        selection=[
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        string="Ngưỡng ưu tiên AI",
        default="high",
    )
    payload_json = fields.Text(
        string="Kết quả JSON (D8)",
        readonly=True,
    )
    payload_summary = fields.Char(
        string="Tóm tắt KPI",
        compute="_compute_payload_summary",
        store=True,
    )

    @api.depends("report_type", "date_from", "date_to", "created_by")
    def _compute_name(self) -> None:
        label_map = dict(self._fields["report_type"].selection)
        for rec in self:
            r_label = label_map.get(rec.report_type, rec.report_type or "Report")
            d_from = rec.date_from.isoformat() if rec.date_from else "..."
            d_to = rec.date_to.isoformat() if rec.date_to else "..."
            rec.name = f"{r_label} ({d_from} -> {d_to})"

    @api.depends("report_type", "payload_json")
    def _compute_payload_summary(self) -> None:
        for rec in self:
            if not rec.payload_json:
                rec.payload_summary = ""
                continue
            try:
                data = json.loads(rec.payload_json)
            except (TypeError, ValueError):
                rec.payload_summary = ""
                continue

            if rec.report_type == "pipeline_funnel":
                rec.payload_summary = (
                    f"Total: {data.get('total', 0)} | "
                    f"Won: {data.get('won_count', 0)} | "
                    f"Win rate: {data.get('win_rate', 0.0)}%"
                )
            elif rec.report_type == "lost_reason":
                rec.payload_summary = f"Total Lost: {data.get('total_lost', 0)}"
            elif rec.report_type == "ai_calibration":
                rec.payload_summary = (
                    f"Total: {data.get('total', 0)} | "
                    f"Acc: {data.get('accuracy', 0.0)}% | "
                    f"Prec: {data.get('precision', 0.0)}% | "
                    f"Rec: {data.get('recall', 0.0)}%"
                )
            else:
                rec.payload_summary = ""

    def _is_sales_manager(self) -> bool:
        """Kiểm tra quyền Sales Manager ở phía server/ORM."""
        return self.env.user.has_group("sales_team.group_sale_manager")

    def _build_report_filter(self) -> ReportFilter:
        self.ensure_one()
        is_manager = self._is_sales_manager()
        role = "manager" if is_manager else "salesperson"

        # Chặn vượt quyền trực tiếp ở tầng ORM trước khi đọc dữ liệu
        if not is_manager:
            if self.scope_all_team:
                raise AccessError(_("Salesperson không có quyền xem toàn đội (scope_all_team=True)."))
            if self.requested_user_id and self.requested_user_id.id != self.env.user.id:
                raise AccessError(_("Salesperson không có quyền xem báo cáo của nhân viên khác."))

        return ReportFilter(
            date_from=self.date_from,
            date_to=self.date_to,
            user_id=self.env.user.id,
            role=role,
            team_id=self.team_id.id if self.team_id else None,
            requested_user_id=self.requested_user_id.id if self.requested_user_id else None,
            scope_all_team=bool(self.scope_all_team),
        )

    def _build_lead_domain(self) -> List[Any]:
        """Xây dựng domain đọc D1 (crm.lead) khớp chặt với quyền hiện tại."""
        self.ensure_one()
        domain: List[Any] = []
        if not self._is_sales_manager():
            domain.append(("user_id", "=", self.env.user.id))
        else:
            if self.requested_user_id:
                domain.append(("user_id", "=", self.requested_user_id.id))
            if self.team_id:
                domain.append(("team_id", "=", self.team_id.id))
            if not self.requested_user_id and not self.team_id and not self.scope_all_team:
                domain.append(("user_id", "=", self.env.user.id))
        return domain

    def _read_d1_leads(self) -> List[Dict[str, Any]]:
        """Chỉ ĐỌC dữ liệu từ D1 (crm.lead) kèm ánh xạ D4/D5/D6 ở chế độ read-only."""
        self.ensure_one()
        Lead = self.env["crm.lead"]
        domain = self._build_lead_domain()
        leads = Lead.search(domain)

        # Chỉ ĐỌC thông tin bổ sung từ D5 (erp.lead.score.log) nếu model đã đăng ký
        score_map: Dict[int, Any] = {}
        if "erp.lead.score.log" in self.env and leads:
            score_logs = self.env["erp.lead.score.log"].search(
                [("lead_id", "in", leads.ids)],
                order="id desc",
            )
            for log in score_logs:
                lid = log.lead_id.id
                if lid not in score_map:
                    score_map[lid] = getattr(log, "priority_tier", None) or getattr(log, "ai_priority", None)

        # Chỉ ĐỌC cảnh báo trùng từ D4 (erp.duplicate.alert) nếu cần đếm tham chiếu
        if "erp.duplicate.alert" in self.env and leads:
            self.env["erp.duplicate.alert"].search_count([("lead_id", "in", leads.ids)])

        # Chỉ ĐỌC hoạt động từ D6 (mail.activity) nếu cần đếm tham chiếu
        if "mail.activity" in self.env and leads:
            self.env["mail.activity"].search_count(
                [("res_model", "=", "crm.lead"), ("res_id", "in", leads.ids)]
            )

        records: List[Dict[str, Any]] = []
        for lead in leads:
            stage_code = self._map_lead_stage(lead)
            ai_priority = (
                score_map.get(lead.id)
                or getattr(lead, "ai_priority", None)
                or getattr(lead, "priority_tier", None)
            )
            records.append(
                {
                    "id": lead.id,
                    "user_id": lead.user_id.id if lead.user_id else None,
                    "team_id": lead.team_id.id if lead.team_id else None,
                    "stage": stage_code,
                    "expected_revenue": lead.expected_revenue or 0.0,
                    "lost_reason": lead.lost_reason_id.name if lead.lost_reason_id else None,
                    "ai_priority": ai_priority,
                    "created_at": lead.create_date.date() if lead.create_date else None,
                    "date_closed": lead.date_closed.date() if lead.date_closed else None,
                }
            )
        return records

    @staticmethod
    def _map_lead_stage(lead: Any) -> str:
        """Ánh xạ stage của crm.lead sang mã chuẩn Flow 5."""
        if not lead.active and getattr(lead, "probability", 0) == 0:
            return "lost"
        if lead.stage_id:
            if getattr(lead.stage_id, "is_won", False):
                return "won"
            stage_name = (lead.stage_id.name or "").strip().lower()
            if "lost" in stage_name:
                return "lost"
            if "propos" in stage_name:
                return "proposition"
            if "qualif" in stage_name:
                return "qualified"
        return "new"

    def action_generate_snapshot(self) -> Dict[str, Any]:
        """Sinh báo cáo Flow 5 và lưu payload_json vào bảng erp_report_snapshot (D8).

        Không gọi self.env.cr.commit().
        """
        for rec in self:
            try:
                report_filter = rec._build_report_filter()
                records = rec._read_d1_leads()

                if rec.report_type == "pipeline_funnel":
                    result = PipelineFunnelReport(report_filter).generate(records)
                elif rec.report_type == "lost_reason":
                    result = LostReasonReport(report_filter).generate(records)
                elif rec.report_type == "ai_calibration":
                    threshold = rec.ai_threshold or PriorityTier.HIGH
                    result = AICalibrationReport(
                        report_filter,
                        high_priority_threshold=threshold,
                    ).generate(records)
                else:
                    raise ValidationError(_("Loại báo cáo không hợp lệ: %s") % rec.report_type)
            except PermissionError as exc:
                raise AccessError(str(exc)) from exc
            except ValueError as exc:
                raise ValidationError(str(exc)) from exc

            rec.write({"payload_json": json.dumps(result, ensure_ascii=False, indent=2)})

        return {"type": "ir.actions.client", "tag": "display_notification", "params": {
            "title": _("Hoàn tất"),
            "message": _("Đã tạo bản chụp báo cáo KPI thành công."),
            "type": "success",
            "sticky": False,
        }}

    @api.model_create_multi
    def create(self, vals_list: List[Dict[str, Any]]) -> Any:
        is_manager = self._is_sales_manager()
        for vals in vals_list:
            if not is_manager:
                if vals.get("scope_all_team"):
                    raise AccessError(_("Salesperson không được phép tạo bản chụp toàn đội."))
                req_uid = vals.get("requested_user_id")
                if req_uid and req_uid != self.env.user.id:
                    raise AccessError(_("Salesperson không được phép tạo bản chụp cho người khác."))
            vals.setdefault("created_by", self.env.user.id)
        return super().create(vals_list)