from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError

CONSENT_CHANNELS = [
    ("phone", "Điện thoại"),
    ("email", "Email"),
    ("web", "Website / biểu mẫu"),
    ("in_person", "Trực tiếp"),
    ("other", "Khác"),
]


class ErpConsentLog(models.Model):
    """Bằng chứng consent (D2, bảng erp_consent_log).

    UC: Ghi nhận consent (U1, QT5). UML: ERD ERP_CONSENT_LOG.
    Chỉ thêm mới, do crm.lead tự ghi khi consent_granted thay đổi.
    """

    _name = "erp.consent.log"
    _description = "Lịch sử consent"
    _order = "recorded_at desc, id desc"

    lead_id = fields.Many2one("crm.lead", string="Lead", required=True, ondelete="restrict", index=True, readonly=True)
    partner_id = fields.Many2one("res.partner", string="Khách hàng", ondelete="restrict", index=True, readonly=True)
    granted = fields.Boolean(string="Đồng ý", readonly=True)
    channel = fields.Selection(CONSENT_CHANNELS, string="Kênh", required=True, readonly=True)
    recorded_at = fields.Datetime(string="Thời điểm", required=True, default=fields.Datetime.now, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.su:
            raise AccessError("Lịch sử consent chỉ được hệ thống ghi tự động.")
        return super().create(vals_list)

    def write(self, vals):
        raise UserError("Không được sửa lịch sử consent.")

    @api.ondelete(at_uninstall=False)
    def _unlink_forbidden(self):
        raise UserError("Không được xóa lịch sử consent.")
