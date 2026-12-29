from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

from ..services.flow2_dedup import ExactDuplicateMatcher, FuzzyDuplicateMatcher, LeadRecord
from ..utils.normalizers import normalize_email, normalize_name, normalize_phone
from .erp_consent_log import CONSENT_CHANNELS

# Loại Activity được coi là "liên hệ khách hàng" (QT5)
CONTACT_ACTIVITY_XMLIDS = (
    "mail.mail_activity_data_call",
    "mail.mail_activity_data_email",
    "mail.mail_activity_data_meeting",
)


def _contact_activity_type_ids(env):
    types = (env.ref(xmlid, raise_if_not_found=False) for xmlid in CONTACT_ACTIVITY_XMLIDS)
    return [t.id for t in types if t]


class CrmLeadFlow2(models.Model):
    """UC: Ghi nhận consent (U1), Kiểm tra lead trùng (U2) include Kiểm tra consent QT5 (U0).

    UML: model này dựng LeadRecord, gọi BaseDuplicateMatcher.find_matches()
    (ExactDuplicateMatcher, FuzzyDuplicateMatcher) và lưu DuplicateAlert vào D4.
    DFD P2: 2.1 consent -> 2.2 chuẩn hóa (D1) -> 2.3 so trùng (D4).
    """

    _inherit = "crm.lead"

    consent_granted = fields.Boolean(string="Khách đồng ý liên hệ", default=False, copy=False, tracking=True)
    consent_channel = fields.Selection(CONSENT_CHANNELS, string="Kênh consent", default="other", copy=False)
    phone_norm = fields.Char(string="SĐT chuẩn hóa", compute="_compute_flow2_keys", store=True, index=True)
    email_norm = fields.Char(string="Email chuẩn hóa", compute="_compute_flow2_keys", store=True, index=True)
    consent_log_ids = fields.One2many("erp.consent.log", "lead_id", string="Lịch sử consent", readonly=True)
    flow2_alert_ids = fields.Many2many("erp.duplicate.alert", string="Cảnh báo trùng", compute="_compute_flow2_alert_ids")

    @api.depends("consent_granted", "phone", "email_from")
    def _compute_flow2_keys(self):
        """QT5 fail-closed: không có consent thì không giữ khóa so trùng."""
        for lead in self:
            allowed = lead.consent_granted
            lead.phone_norm = allowed and normalize_phone(lead.phone or None) or False
            lead.email_norm = allowed and normalize_email(lead.email_from or None) or False

    def _compute_flow2_alert_ids(self):
        Alert = self.env["erp.duplicate.alert"]
        for lead in self:
            lead.flow2_alert_ids = Alert.search(
                ["|", ("source_lead_id", "=", lead.id), ("matched_lead_id", "=", lead.id)]
            )

    # ----- Consent (QT5) -----

    @api.model_create_multi
    def create(self, vals_list):
        leads = super().create(vals_list)
        leads.filtered("consent_granted")._flow2_log_consent()
        return leads

    def write(self, vals):
        if "consent_granted" not in vals:
            return super().write(vals)
        changed = self.filtered(lambda lead: lead.consent_granted != bool(vals["consent_granted"]))
        result = super().write(vals)
        changed._flow2_log_consent()
        changed.filtered(lambda lead: not lead.consent_granted)._flow2_stop_contact()
        return result

    def _flow2_log_consent(self):
        self.env["erp.consent.log"].sudo().create([
            {
                "lead_id": lead.id,
                "partner_id": lead.partner_id.id,
                "granted": lead.consent_granted,
                "channel": lead.consent_channel or "other",
            }
            for lead in self
        ])

    def _flow2_stop_contact(self):
        """Rút consent: lưu trữ (không xóa) các Activity liên hệ còn mở."""
        if not self:
            return
        activities = self.env["mail.activity"].sudo().search([
            ("res_model", "=", "crm.lead"),
            ("res_id", "in", self.ids),
            ("activity_type_id", "in", _contact_activity_type_ids(self.env)),
        ])
        activities.write({"active": False})
        for lead in self:
            lead.message_post(body="QT5: đã rút consent, dừng liên hệ và loại khỏi AI / so trùng.")

    def message_post(self, **kwargs):
        """QT5: chặn tin gửi ra ngoài khi chưa có consent; ghi chú nội bộ vẫn được."""
        if kwargs.get("message_type") == "comment":
            subtype_id = kwargs.get("subtype_id")
            if not subtype_id and kwargs.get("subtype_xmlid"):
                subtype_id = self.env["ir.model.data"]._xmlid_to_res_id(kwargs["subtype_xmlid"])
            external = subtype_id and not self.env["mail.message.subtype"].sudo().browse(subtype_id).internal
            if external and not all(self.mapped("consent_granted")):
                raise UserError("QT5: lead chưa có consent, không được gửi tin cho khách.")
        return super().message_post(**kwargs)

    def _flow2_filter_ai_eligible(self):
        """Flow 3 (AI scoring) phải gọi hàm này trước khi xử lý lead."""
        return self.filtered("consent_granted")

    # ----- So trùng (CRM-AI-02) -----

    def _flow2_record(self):
        self.ensure_one()
        name = self.contact_name or self.partner_id.name or None
        return LeadRecord(
            lead_id=self.id,
            name=normalize_name(name),
            phone=self.phone or None,
            email=self.email_from or None,
            consent_granted=self.consent_granted,
        )

    def action_flow2_check_duplicates(self):
        """UC U2: chỉ tạo cảnh báo pending, không bao giờ tự gộp."""
        self.check_access("write")
        Alert = self.env["erp.duplicate.alert"].sudo()
        matchers = (ExactDuplicateMatcher(), FuzzyDuplicateMatcher())
        # sudo: phải thấy lead của đồng nghiệp thì mới phát hiện được trùng
        pool = self.sudo().search([("consent_granted", "=", True), ("active", "=", True)])
        records = [lead._flow2_record() for lead in pool]
        created = blocked = 0
        for lead in self:
            if not lead.consent_granted or not lead.active:
                blocked += 1
                continue
            source = lead.sudo()._flow2_record()
            for matcher in matchers:
                for found in matcher.find_matches(source, records).alerts:
                    pair = [found.source_lead_id, found.matched_lead_id]
                    if Alert.search_count([("source_lead_id", "in", pair), ("matched_lead_id", "in", pair)], limit=1):
                        continue
                    Alert.create({
                        "source_lead_id": found.source_lead_id,
                        "matched_lead_id": found.matched_lead_id,
                        "similarity_score": found.similarity_score,
                        "match_rule": found.match_rule,
                        "status": found.status.value,
                    })
                    created += 1
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "message": "Tạo %s cảnh báo trùng; bỏ qua %s lead (chưa consent hoặc đã lưu trữ)." % (created, blocked),
                "type": "info",
                "next": {"type": "ir.actions.client", "tag": "soft_reload"},
            },
        }

    def _merge_opportunity(self, *args, **kwargs):
        """QT4: chức năng Merge có sẵn của Odoo xóa lead phụ, không cho Salesperson dùng."""
        if not self.env.su and not self.env.user.has_group("sales_team.group_sale_manager"):
            raise AccessError("QT4: chỉ Manager được gộp lead.")
        return super()._merge_opportunity(*args, **kwargs)


class MailActivityFlow2(models.Model):
    """QT5: không lên lịch gọi / email / họp cho lead chưa có consent."""

    _inherit = "mail.activity"

    @api.constrains("res_model_id", "res_id", "activity_type_id")
    def _check_flow2_consent(self):
        blocked_types = _contact_activity_type_ids(self.env)
        for activity in self:
            if not activity.res_id or activity.res_model != "crm.lead" or activity.activity_type_id.id not in blocked_types:
                continue
            if not self.env["crm.lead"].sudo().browse(activity.res_id).consent_granted:
                raise ValidationError("QT5: lead chưa có consent, không được lên lịch liên hệ.")
