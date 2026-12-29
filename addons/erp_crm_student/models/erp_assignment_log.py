from odoo import fields, models
from odoo.exceptions import UserError


class ErpAssignmentLog(models.Model):
    """Lịch sử phân công (D7, bảng erp_assignment_log).

    UC: Phân công Lead (P4), bước ghi vết. Chỉ thêm mới, không sửa, không xóa.
    """

    _name = "erp.assignment.log"
    _description = "Lịch sử phân công Lead"
    _order = "assigned_at desc, id desc"

    lead_id = fields.Many2one("crm.lead", required=True, ondelete="cascade", index=True, readonly=True)
    assigned_user_id = fields.Many2one("res.users", required=True, ondelete="restrict", readonly=True)
    # Lưu đội tại thời điểm phân công, để Lead đổi đội không làm lệch vòng xoay
    team_id = fields.Many2one("crm.team", string="Đội lúc phân công", index=True, readonly=True)
    strategy_name = fields.Selection(
        [("round_robin", "Xoay vòng"), ("priority", "Theo ưu tiên")],
        required=True, readonly=True,
    )
    assigned_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True)

    def write(self, vals):
        raise UserError("Không được sửa lịch sử phân công.")

    def unlink(self):
        raise UserError("Không được xóa lịch sử phân công.")