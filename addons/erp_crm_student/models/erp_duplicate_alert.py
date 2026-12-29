from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError

from ..services.constants import DuplicateStatus, UserRoleScope
from ..services.flow2_dedup import DedupError, DuplicateAlert, resolve_alert

# Chỉ hai nút Gộp / Bỏ qua (hoặc hệ thống) được đổi các trường này
_PROTECTED = {
    "source_lead_id", "matched_lead_id", "similarity_score", "match_rule",
    "status", "resolved_by", "resolved_at",
}


class ErpDuplicateAlert(models.Model):
    """Cảnh báo lead nghi trùng (D4, bảng erp_duplicate_alert).

    UC: Xem cảnh báo (U3), Bỏ qua (U4), Duyệt gộp (U5, QT4).
    UML: bản lưu trữ của dataclass DuplicateAlert; chuyển trạng thái qua resolve_alert().
    """

    _name = "erp.duplicate.alert"
    _description = "Cảnh báo lead trùng"
    _order = "create_date desc, id desc"

    source_lead_id = fields.Many2one("crm.lead", string="Lead nguồn", required=True, ondelete="restrict", index=True, readonly=True)
    matched_lead_id = fields.Many2one("crm.lead", string="Lead nghi trùng", required=True, ondelete="restrict", index=True, readonly=True)
    similarity_score = fields.Float(string="Điểm giống", digits=(5, 4), required=True, readonly=True)
    match_rule = fields.Char(string="Luật khớp", required=True, readonly=True)
    status = fields.Selection(
        [
            (DuplicateStatus.PENDING.value, "Chờ xử lý"),
            (DuplicateStatus.MERGED.value, "Đã gộp"),
            (DuplicateStatus.IGNORED.value, "Đã bỏ qua"),
        ],
        string="Trạng thái", required=True, default=DuplicateStatus.PENDING.value, readonly=True, index=True,
    )
    resolution_note = fields.Text(string="Ghi chú xử lý")
    resolved_by = fields.Many2one("res.users", string="Người xử lý", readonly=True)
    resolved_at = fields.Datetime(string="Thời điểm xử lý", readonly=True)

    _source_matched_diff = models.Constraint(
        "CHECK (source_lead_id <> matched_lead_id)",
        "Lead nguồn phải khác lead nghi trùng.",
    )
    # Tên index trong PostgreSQL: erp_duplicate_alert_pair_uniq
    _pair_uniq = models.UniqueIndex(
        "(LEAST(source_lead_id, matched_lead_id), GREATEST(source_lead_id, matched_lead_id))",
        "Cặp lead này đã có cảnh báo trùng.",
    )

    @api.depends("source_lead_id", "matched_lead_id")
    def _compute_display_name(self):
        for alert in self:
            alert.display_name = "Trùng #%s - #%s" % (alert.source_lead_id.id, alert.matched_lead_id.id)

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.su:
            raise AccessError("Cảnh báo trùng chỉ được tạo bằng chức năng Kiểm tra trùng.")
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.su:
            if _PROTECTED & set(vals):
                raise AccessError("Hãy dùng nút Gộp hoặc Bỏ qua.")
            if any(a.status != DuplicateStatus.PENDING.value for a in self):
                raise UserError("Cảnh báo đã xử lý, không được sửa.")
        return super().write(vals)

    @api.ondelete(at_uninstall=False)
    def _unlink_forbidden(self):
        raise UserError("Không được xóa cảnh báo trùng (cần để không cảnh báo lại cặp cũ).")

    def _flow2_role(self):
        """Ánh xạ nhóm quyền Odoo sang UserRoleScope."""
        if self.env.user.has_group("sales_team.group_sale_manager"):
            return UserRoleScope.MANAGER
        if self.env.user.has_group("sales_team.group_sale_salesman"):
            return UserRoleScope.SALESPERSON
        raise AccessError("Bạn không có quyền xử lý cảnh báo trùng.")

    def _flow2_resolve(self, new_status):
        """Kiểm tra quyền và luật ở máy chủ, sau đó mới ghi bằng sudo()."""
        self.ensure_one()
        self.check_access("write")
        role = self._flow2_role()
        leads = self.source_lead_id | self.matched_lead_id
        if role is UserRoleScope.SALESPERSON and not leads._filtered_access("write"):
            raise AccessError("Bạn không phụ trách lead nào trong cảnh báo này.")
        self.lock_for_update()  # tránh hai người xử lý cùng lúc
        current = DuplicateAlert(
            self.source_lead_id.id, self.matched_lead_id.id, self.similarity_score,
            self.match_rule, DuplicateStatus(self.status), self.resolution_note or "",
        )
        try:
            result = resolve_alert(current, new_status, role, self.resolution_note or "")
        except DedupError as error:
            raise UserError(str(error)) from error
        self.sudo().write({
            "status": result.status.value,
            "resolution_note": result.resolution_note,
            "resolved_by": self.env.uid,
            "resolved_at": fields.Datetime.now(),
        })

    def action_merge(self):
        """UC U5 (QT4): Manager duyệt gộp, bản phụ được Archive, không xóa.

        Quy ước: giữ lead tạo trước (id nhỏ hơn) làm bản chính.
        """
        self.ensure_one()
        leads = (self.source_lead_id | self.matched_lead_id).sudo()
        if not all(leads.mapped("consent_granted")):
            raise UserError("QT5: cả hai lead phải còn consent mới được gộp.")
        if not all(leads.mapped("active")):
            raise UserError("Một trong hai lead đã được lưu trữ.")
        self._flow2_resolve(DuplicateStatus.MERGED)  # raise nếu không phải Manager
        primary, secondary = leads.sorted("id")
        secondary.write({"active": False})
        secondary.message_post(body="Đã gộp vào lead #%s và lưu trữ." % primary.id)
        primary.message_post(body="Đã gộp lead phụ #%s (đang lưu trữ)." % secondary.id)
        return True

    def action_ignore(self):
        """UC U4: Salesperson hoặc Manager bỏ qua, bắt buộc ghi lý do."""
        self._flow2_resolve(DuplicateStatus.IGNORED)
        return True
