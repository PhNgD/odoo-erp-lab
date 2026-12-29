"""Bang lich su cham diem AI cho Flow 3 (P3 / CRM-AI-01)."""

from odoo import fields, models

from ..services.constants import PriorityTier


class ErpLeadScoreLog(models.Model):
    """Luu vet ket qua cham diem Lead; khop 100% ScoringResult.to_log_dict()."""

    _name = "erp.lead.score.log"
    _description = "Lịch sử chấm điểm AI của Lead"
    _order = "created_at desc, id desc"

    lead_id = fields.Many2one(
        "crm.lead",
        string="Lead / Cơ hội",
        required=True,
        ondelete="cascade",
        index=True,
    )
    score = fields.Float(
        string="Điểm AI",
        required=True,
        digits=(5, 2),
    )
    priority_tier = fields.Selection(
        selection=[
            (PriorityTier.LOW.value, "Thấp"),
            (PriorityTier.MEDIUM.value, "Trung bình"),
            (PriorityTier.HIGH.value, "Cao"),
        ],
        string="Hạng ưu tiên",
        required=True,
    )
    scorer_version = fields.Char(
        string="Phiên bản bộ chấm điểm",
        required=True,
    )
    eligible_for_outreach = fields.Boolean(
        string="Đủ điều kiện liên hệ (QT5)",
        required=True,
        default=False,
    )
    reasons_json = fields.Text(
        string="Lý do (JSON)",
        required=True,
        default="[]",
    )
    created_at = fields.Datetime(
        string="Thời điểm chấm",
        required=True,
        default=fields.Datetime.now,
        readonly=True,
    )

    _check_score_range = models.Constraint(
        "CHECK (score >= 0 AND score <= 100)",
        "Điểm AI phải nằm trong đoạn [0, 100].",
    )
