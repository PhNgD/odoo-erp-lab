"""Flow 3 (P3) - Tich hop cham diem tiem nang Lead (CRM-AI-01) vao crm.lead."""

from odoo import _, fields, models
from odoo.exceptions import UserError

from ..services.constants import PriorityTier
from ..services.flow3_scoring import (
    BaseLeadScorer,
    LeadFeatures,
    RuleBasedScorer,
    ScoringError,
)


class CrmLeadFlow3(models.Model):
    """Ke thua crm.lead de goi RuleBasedScorer (services/flow3_scoring.py).

    Anh xa UC/UML:
    - Tien trinh DFD: P3 (doc D1 crm.lead, cap nhat D1 & ghi lich su D5 erp_lead_score_log).
    - Rang buoc QT5: chua co consent_granted thi eligible_for_outreach = False (fail-closed).
    """

    _inherit = "crm.lead"

    ai_score = fields.Float(
        string="Điểm AI",
        digits=(5, 2),
        readonly=True,
        copy=False,
    )
    ai_priority = fields.Selection(
        selection=[
            (PriorityTier.LOW.value, "Thấp"),
            (PriorityTier.MEDIUM.value, "Trung bình"),
            (PriorityTier.HIGH.value, "Cao"),
        ],
        string="Hạng ưu tiên AI",
        readonly=True,
        copy=False,
    )
    ai_eligible_for_outreach = fields.Boolean(
        string="Đủ điều kiện liên hệ (QT5)",
        readonly=True,
        copy=False,
        default=False,
    )
    ai_score_reasons = fields.Text(
        string="Lý do chấm điểm AI",
        readonly=True,
        copy=False,
    )
    ai_score_log_ids = fields.One2many(
        "erp.lead.score.log",
        "lead_id",
        string="Lịch sử chấm điểm AI",
        readonly=True,
    )

    def _get_lead_scorer(self) -> BaseLeadScorer:
        """Tra ve chien luoc cham diem mac dinh (co the thay bang MLScorer o Tuan 6)."""
        return RuleBasedScorer()

    def _has_marketing_consent(self) -> bool:
        """Doc consent_granted theo nguyen tac fail-closed khi Flow 2 (KAN-20) chua gop."""
        self.ensure_one()
        if "consent_granted" in self._fields:
            return bool(self["consent_granted"])
        return False

    def _build_scoring_features(self) -> LeadFeatures:
        """Chuyen doi truong ORM crm.lead sang dataclass LeadFeatures."""
        self.ensure_one()
        if not isinstance(self.id, int) or self.id <= 0:
            raise UserError(_("Vui lòng lưu Lead trước khi chấm điểm AI."))
        return LeadFeatures(
            lead_id=int(self.id),
            expected_revenue=float(self.expected_revenue or 0.0),
            has_email=bool((self.email_from or "").strip()),
            has_phone=bool((self.phone or "").strip()),
            consent_granted=self._has_marketing_consent(),
        )

    def check_outreach_allowed(self) -> None:
        """Chan lien he / outreach neu Lead chua co dong y lien he hop le (QT5)."""
        for lead in self:
            if not lead._has_marketing_consent():
                raise UserError(
                    _("Lead '%s' chưa có đồng ý liên hệ hợp lệ (QT5), không được thực hiện outreach.")
                    % (lead.name or lead.id)
                )

    def action_score_lead(self) -> bool:
        """Corresponds to BaseLeadScorer.score(features) -> cap nhat crm.lead & ghi D5."""
        scorer = self._get_lead_scorer()
        log_model = self.env["erp.lead.score.log"]

        for lead in self:
            features = lead._build_scoring_features()
            try:
                result = scorer.score(features)
            except ScoringError as exc:
                raise UserError(str(exc)) from exc

            lead.write(
                {
                    "ai_score": result.score,
                    "ai_priority": result.priority_tier.value,
                    "ai_eligible_for_outreach": result.eligible_for_outreach,
                    "ai_score_reasons": "\n".join(f"- {reason}" for reason in result.reasons),
                }
            )
            log_model.create(result.to_log_dict())
        return True

    def action_open_ai_score_logs(self) -> dict:
        """Mo danh sach lich su cham diem AI chi loc theo Lead hien tai."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Lịch sử chấm điểm AI"),
            "res_model": "erp.lead.score.log",
            "view_mode": "list,form",
            "domain": [("lead_id", "=", self.id)],
            "context": {"create": False},
        }
