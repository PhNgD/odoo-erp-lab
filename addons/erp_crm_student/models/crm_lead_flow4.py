from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError

from ..services.constants import PriorityTier
from ..services.flow4_assignment import (
    Activity,
    Employee,
    Lead,
    PriorityBasedAssigner,
    RoundRobinAssigner,
    is_overdue,
)

# SLA tạm QT3 (KAN-6), CHỜ GIẢNG VIÊN XÁC NHẬN
FIRST_RESPONSE_DAYS = 1  # 24h, date_deadline của Odoo chỉ tính theo ngày
ESCALATION_DAYS = (3, 7, 14)

STRATEGIES = {
    "round_robin": RoundRobinAssigner,
    "priority": PriorityBasedAssigner,
}


class MailActivityFlow4(models.Model):
    """Đánh dấu Activity đầu tiên của Flow 4 (D6) để chống trùng và leo thang."""

    _inherit = "mail.activity"

    flow4_first = fields.Boolean(readonly=True, index=True)
    flow4_escalation_level = fields.Integer(readonly=True, default=0)


class CrmLeadFlow4(models.Model):
    """UC: Phân công Lead và tạo hoạt động chăm sóc đầu tiên (P4).

    UML: model này là nơi gọi BaseAssignmentStrategy
    (RoundRobinAssigner, PriorityBasedAssigner) và hàm is_overdue.
    """

    _inherit = "crm.lead"

    flow4_log_ids = fields.One2many("erp.assignment.log", "lead_id", string="Lịch sử phân công", readonly=True)
    # Đã phân công nhưng chưa tạo được Activity gọi điện vì chưa có consent (QT5)
    flow4_waiting_consent = fields.Boolean(readonly=True, copy=False)

    def action_flow4_assign_round_robin(self):
        return self._flow4_assign("round_robin")

    def action_flow4_assign_priority(self):
        return self._flow4_assign("priority")

    def _flow4_priority(self):
        """Lấy ai_priority của Flow 3, chưa chấm điểm thì coi là LOW."""
        self.ensure_one()
        if "ai_priority" in self._fields and self.ai_priority:
            return self.ai_priority
        return PriorityTier.LOW

    def _flow4_is_resend(self):
        """Đã phân công và người phụ trách chưa đổi: coi là yêu cầu gửi lại (P4-07)."""
        self.ensure_one()
        last = self.flow4_log_ids.sorted(lambda log: (log.assigned_at, log.id), reverse=True)[:1]
        return bool(last) and self.user_id == last.assigned_user_id

    def _flow4_members_in_turn(self, team):
        """Xếp thành viên để người kế tiếp (theo log gần nhất của đội) đứng đầu."""
        members = team.member_ids.filtered(lambda u: u.active and not u.share).sorted("id")
        if not team.member_ids:
            raise UserError("Đội bán hàng '%s' chưa có thành viên." % team.name)
        if not members:
            raise UserError("Đội '%s' không có nhân viên trực." % team.name)
        last = self.env["erp.assignment.log"].search(
            [
                "|", ("team_id", "=", team.id),
                # log cũ chưa có team_id
                "&", ("team_id", "=", False), ("lead_id.team_id", "=", team.id),
            ], limit=1, order="assigned_at desc, id desc"
        )
        ids = members.ids
        if last:
            start = next((i for i, uid in enumerate(ids) if uid > last.assigned_user_id.id), 0)
            ids = ids[start:] + ids[:start]
        return [Employee(uid, self.env["res.users"].browse(uid).name) for uid in ids]

    def _flow4_assign(self, strategy):
        if not self.env.user.has_group("sales_team.group_sale_manager"):
            raise AccessError("Chỉ quản lý kinh doanh được phân công Lead.")
        self.check_access("write")
        self.lock_for_update()  # tránh bấm hai lần cùng lúc

        pending = self.filtered(lambda lead: not lead._flow4_is_resend())
        without_team = pending.filtered(lambda lead: not lead.team_id)
        if without_team:
            raise UserError("Lead chưa có đội bán hàng: %s" % ", ".join(without_team.mapped("name")))

        pending.team_id.lock_for_update()  # khóa mọi đội trước khi xoay vòng
        for team in pending.team_id:
            leads = pending.filtered(lambda lead: lead.team_id == team)
            employees = self._flow4_members_in_turn(team)
            results = STRATEGIES[strategy]().assign(
                [Lead(lead.id, lead._flow4_priority()) for lead in leads], employees
            )
            for result in results:
                lead = self.browse(result.lead_id)
                lead.user_id = result.employee_id
                self.env["erp.assignment.log"].sudo().create({
                    "lead_id": lead.id,
                    "assigned_user_id": result.employee_id,
                    "team_id": team.id,
                    "strategy_name": strategy,
                })
                lead._flow4_ensure_first_activity()

        # Gửi lại yêu cầu: tạo bù Activity cho Lead vừa được cấp consent
        for lead in (self - pending).filtered("flow4_waiting_consent"):
            lead._flow4_ensure_first_activity()

        message = "Đã phân công %s Lead, bỏ qua %s Lead đã phân công." % (
            len(pending), len(self) - len(pending))
        waiting = len(self.filtered("flow4_waiting_consent"))
        if waiting:
            message += " %s Lead chưa có consent nên chưa tạo lịch gọi." % waiting
        return self._flow4_notify(message)

    def _flow4_ensure_first_activity(self):
        """Tạo đúng một Activity đầu tiên; nếu còn mở thì chuyển cho người mới."""
        self.ensure_one()
        activity = self.env["mail.activity"].sudo().search([
            ("res_model", "=", self._name),
            ("res_id", "=", self.id),
            ("flow4_first", "=", True),
        ], limit=1)
        if activity:
            activity.user_id = self.user_id
            return activity
        # QT5 (Flow 2): chưa có consent thì không tạo lịch gọi, tránh rollback cả lô
        if not ("consent_granted" in self._fields and self.consent_granted):
            self.flow4_waiting_consent = True
            return self.env["mail.activity"]
        self.flow4_waiting_consent = False
        return self.activity_schedule(
            "mail.mail_activity_data_call",
            date_deadline=fields.Date.context_today(self) + timedelta(days=FIRST_RESPONSE_DAYS),
            summary="Liên hệ khách hàng lần đầu",
            user_id=self.user_id.id,
            flow4_first=True,
        )

    def action_flow4_scan_overdue(self):
        if not self.env.user.has_group("sales_team.group_sale_manager"):
            raise AccessError("Chỉ quản lý kinh doanh được quét Activity quá hạn.")
        count = self._flow4_scan_overdue([("res_id", "in", self.ids)])
        return self._flow4_notify("Có %s Activity quá hạn." % count)

    @api.model
    def _cron_flow4_scan_overdue(self):
        self._flow4_scan_overdue([])

    @api.model
    def _flow4_scan_overdue(self, extra_domain):
        """UC: quét quá hạn (Luồng B). Mỗi mốc leo thang chỉ thông báo một lần."""
        today = fields.Date.context_today(self)
        activities = self.env["mail.activity"].search([
            ("res_model", "=", "crm.lead"),
            ("date_deadline", "<", today),
        ] + extra_domain)
        # Chỉ xét Lead còn mở: bỏ archived, Lost, Won
        open_ids = set(self.search([
            ("id", "in", activities.mapped("res_id")),
            ("active", "=", True),
            ("won_status", "=", "pending"),
        ]).ids)
        count = 0
        for activity in activities.filtered(lambda a: a.res_id in open_ids):
            if not is_overdue(Activity(activity.id, activity.date_deadline, not activity.active), today):
                continue
            count += 1
            days = (today - activity.date_deadline).days
            level = sum(days >= limit for limit in ESCALATION_DAYS)
            if activity.flow4_first and level > activity.flow4_escalation_level:
                lead = self.browse(activity.res_id)
                partners = activity.user_id.partner_id | lead.team_id.user_id.partner_id
                lead.message_post(
                    body="Activity đầu tiên quá hạn %s ngày (SLA tạm QT3, mức %s)." % (days, level),
                    partner_ids=partners.ids,
                    subtype_xmlid="mail.mt_note",
                )
                activity.sudo().flow4_escalation_level = level
        return count

    def _flow4_notify(self, message):
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "message": message,
                "type": "info",
                "next": {"type": "ir.actions.client", "tag": "soft_reload"},
            },
        }
