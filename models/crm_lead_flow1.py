
"""Flow 1 - Tích hợp vòng đời Lead/Opportunity vào Odoo 19."""

from __future__ import annotations

from typing import Any

from odoo import fields, models
from odoo.exceptions import UserError

from ..services.constants import LeadStageCode
from ..services.flow1_pipeline import (
    StandardPipelinePolicy,
    ClosedLostPolicy,
)


class CrmLeadFlow1(models.Model):
    """
    Tích hợp Flow 1 - Vòng đời Lead/Opportunity vào Odoo 19.

    Quy tắc nghiệp vụ:
    - New -> Qualified -> Proposition.
    - Chỉ được đóng Won từ Proposition.
    - Đóng Lost bắt buộc có lý do hợp lệ.
    - Không cho chuyển tiếp từ Won/Lost.
    - Opportunity Lost được khôi phục về giai đoạn mở trước đó.
    - QT2: Cấm xóa cứng, chỉ cho phép Archive.
    """

    _inherit = "crm.lead"

    flow1_previous_stage_id = fields.Many2one(
        comodel_name="crm.stage",
        string="Giai đoạn trước khi Lost",
        readonly=True,
        copy=False,
        ondelete="set null",
    )

    # --------------------------------------------------
    # 1. Khởi tạo Policy
    # --------------------------------------------------

    def _flow1_get_standard_policy(self) -> StandardPipelinePolicy:
        """Trả về Policy kiểm soát Pipeline thông thường."""
        return StandardPipelinePolicy()

    def _flow1_get_closed_lost_policy(self) -> ClosedLostPolicy:
        """Trả về Policy kiểm soát Won, Lost và Restore."""
        return ClosedLostPolicy()

    # --------------------------------------------------
    # 2. Ánh xạ giai đoạn Odoo sang Enum nghiệp vụ
    # --------------------------------------------------

    def _flow1_get_stage_code(
        self,
        stage: models.Model | bool,
    ) -> LeadStageCode | None:
        """
        Ánh xạ crm.stage sang LeadStageCode.

        Thứ tự nhận diện:
        1. XML ID của giai đoạn CRM mặc định.
        2. Thuộc tính is_won.
        3. Tên tiếng Anh hoặc tiếng Việt.
        """

        if not stage or not stage.exists():
            return None

        xmlid_mapping = {
            "crm.stage_lead1": LeadStageCode.NEW,
            "crm.stage_lead2": LeadStageCode.QUALIFIED,
            "crm.stage_lead3": LeadStageCode.PROPOSITION,
            "crm.stage_lead4": LeadStageCode.WON,
        }

        for xmlid, stage_code in xmlid_mapping.items():
            reference = self.env.ref(
                xmlid,
                raise_if_not_found=False,
            )
            if reference and stage.id == reference.id:
                return stage_code

        if getattr(stage, "is_won", False):
            return LeadStageCode.WON

        stage_name = " ".join(
            (stage.name or "").strip().casefold().split()
        )

        name_mapping = {
            "new": LeadStageCode.NEW,
            "mới": LeadStageCode.NEW,
            "qualified": LeadStageCode.QUALIFIED,
            "đủ điều kiện": LeadStageCode.QUALIFIED,
            "proposition": LeadStageCode.PROPOSITION,
            "đề xuất": LeadStageCode.PROPOSITION,
            "won": LeadStageCode.WON,
            "đạt": LeadStageCode.WON,
            "thắng": LeadStageCode.WON,
            "lost": LeadStageCode.LOST,
            "mất": LeadStageCode.LOST,
        }

        return name_mapping.get(stage_name)

    def _flow1_get_current_code(self) -> LeadStageCode | None:
        """Xác định trạng thái nghiệp vụ hiện tại của Lead/Opportunity."""

        self.ensure_one()

        if self.won_status == "lost":
            return LeadStageCode.LOST

        if self.won_status == "won":
            return LeadStageCode.WON

        return self._flow1_get_stage_code(self.stage_id)

    # --------------------------------------------------
    # 3. Kiểm tra dữ liệu Lost
    # --------------------------------------------------

    def _flow1_validate_lost_reason(
        self,
        reason_id: Any,
    ) -> models.Model:
        """
        Kiểm tra ID và sự tồn tại của lý do Lost.

        Returns:
            Recordset crm.lost.reason hợp lệ.
        """

        if (
            isinstance(reason_id, bool)
            or not isinstance(reason_id, int)
            or reason_id <= 0
        ):
            raise UserError(
                "Bạn phải chọn Lý do Lost trước khi xác nhận."
            )

        reason = self.env["crm.lost.reason"].browse(
            reason_id
        ).exists()

        if not reason:
            raise UserError(
                "Lý do Lost không tồn tại hoặc không hợp lệ."
            )

        return reason

    # --------------------------------------------------
    # 4. Kiểm soát cập nhật dữ liệu bằng write()
    # --------------------------------------------------

    def write(self, vals: dict[str, Any]) -> bool:
        """
        Kiểm soát thay đổi dữ liệu theo quy tắc Flow 1.

        - Chặn nhảy cóc và chuyển ngược giai đoạn.
        - Chặn chuyển tiếp từ Won/Lost.
        - Chặn chuyển sang Lost trực tiếp bằng stage_id.
        - Kiểm tra lý do Lost hợp lệ.
        - Không cho xóa lý do Lost trực tiếp.
        - Cho phép Odoo hoàn tất đúng luồng action_set_lost().
        """

        if "flow1_previous_stage_id" in vals:
            raise UserError(
                "Không được tự ý thay đổi giai đoạn lưu trước khi Lost."
            )

        standard_policy = self._flow1_get_standard_policy()
        closed_policy = self._flow1_get_closed_lost_policy()

        for lead in self:
            lead_vals = dict(vals)
            current_code = lead._flow1_get_current_code()

            # Không cho xóa lý do Lost trực tiếp.
            if (
                "lost_reason_id" in lead_vals
                and not lead_vals["lost_reason_id"]
                and current_code == LeadStageCode.LOST
            ):
                raise UserError(
                    "Không thể xóa lý do Lost trực tiếp. "
                    "Hãy sử dụng chức năng Khôi phục."
                )

            reason_id = lead_vals.get(
                "lost_reason_id",
                lead.lost_reason_id.id,
            )

            if reason_id:
                lead._flow1_validate_lost_reason(reason_id)

                is_lost_commit = (
                    not lead.active
                    and lead_vals.get("probability") == 0
                    and lead_vals.get("automated_probability") == 0
                    and bool(lead.flow1_previous_stage_id)
                )

                if current_code != LeadStageCode.LOST and not is_lost_commit:
                    raise UserError(
                        "Không được tự ý gán lý do Lost. "
                        "Hãy sử dụng chức năng Lost của CRM."
                    )

            # Xác định giai đoạn đích nếu có thay đổi stage_id.
            if "stage_id" in lead_vals:
                target_stage = self.env["crm.stage"].browse(
                    lead_vals["stage_id"]
                ).exists()

                if not target_stage:
                    raise UserError(
                        "Không tìm thấy giai đoạn CRM hợp lệ."
                    )
            else:
                target_stage = lead.stage_id

            target_code = lead._flow1_get_stage_code(
                target_stage
            )

            if (
                "stage_id" in lead_vals
                and target_code != current_code
            ):
                if current_code is None or target_code is None:
                    raise UserError(
                        "Giai đoạn hiện tại hoặc giai đoạn đích "
                        "chưa được ánh xạ vào Flow 1."
                    )

                if target_code == LeadStageCode.LOST:
                    raise UserError(
                        "Không thể chuyển sang Lost trực tiếp. "
                        "Hãy sử dụng nút Lost và chọn lý do."
                    )

                try:
                    if target_code == LeadStageCode.WON:
                        closed_policy.validate_transition(
                            current_code,
                            target_code,
                        )
                    else:
                        standard_policy.validate_transition(
                            current_code,
                            target_code,
                        )
                except ValueError as error:
                    raise UserError(str(error)) from error

            # Ghi từng bản ghi sau khi đã kiểm tra nghiệp vụ.
            super(CrmLeadFlow1, lead).write(lead_vals)

        return True

    # --------------------------------------------------
    # 5. Kiểm soát thao tác Lost mặc định của Odoo
    # --------------------------------------------------

    def action_set_lost(
        self,
        **additional_values: Any,
    ) -> bool:
        """
        Kiểm soát thao tác Mark Lost được gọi từ wizard CRM.

        Odoo 19 gọi method này với lost_reason_id.
        Lưu giai đoạn trước Lost trước khi Odoo Archive bản ghi.
        """

        reason_id = additional_values.get("lost_reason_id")
        self._flow1_validate_lost_reason(reason_id)

        policy = self._flow1_get_closed_lost_policy()

        # Kiểm tra toàn bộ bản ghi trước khi thực hiện thay đổi.
        for lead in self:
            current_code = lead._flow1_get_current_code()

            if current_code is None:
                raise UserError(
                    "Không xác định được giai đoạn hiện tại."
                )

            try:
                policy.mark_lost(current_code, reason_id)
            except ValueError as error:
                raise UserError(str(error)) from error

            if not lead.stage_id:
                raise UserError(
                    "Không tìm thấy giai đoạn trước khi Lost."
                )

        for lead in self:
            super(CrmLeadFlow1, lead).write({
                "flow1_previous_stage_id": lead.stage_id.id,
            })

        return super().action_set_lost(**additional_values)

    # --------------------------------------------------
    # 6. Kiểm soát thao tác Won mặc định của Odoo
    # --------------------------------------------------

    def action_set_won(self) -> bool:
        """Chỉ cho phép đóng Won từ giai đoạn Proposition."""

        policy = self._flow1_get_closed_lost_policy()

        # Kiểm tra toàn bộ bản ghi trước khi gọi Odoo.
        for lead in self:
            current_code = lead._flow1_get_current_code()

            try:
                policy.mark_won(current_code)
            except ValueError as error:
                raise UserError(str(error)) from error

        return super().action_set_won()

    # --------------------------------------------------
    # 7. QT2 - Chặn xóa cứng
    # --------------------------------------------------

    def unlink(self) -> bool:
        """QT2: Không cho phép xóa cứng Lead/Opportunity."""

        policy = self._flow1_get_closed_lost_policy()

        if not policy.can_hard_delete():
            raise UserError(
                "Không được phép xóa cứng Lead/Cơ hội theo QT2. "
                "Vui lòng sử dụng chức năng Archive."
            )

        return super().unlink()

    # --------------------------------------------------
    # 8. Archive
    # --------------------------------------------------

    def action_flow1_archive(self) -> bool:
        """Lưu trữ Lead/Opportunity thay vì xóa cứng."""

        return self.write({
            "active": False,
        })

    # --------------------------------------------------
    # 9. Restore Opportunity từ Lost
    # --------------------------------------------------

    def action_restore(self) -> bool:
        """
        Ghi đè Restore mặc định của Odoo.

        Opportunity được khôi phục về giai đoạn mở trước Lost.
        Odoo tiếp tục xử lý Unarchive và tính lại xác suất.
        """

        # Kiểm tra toàn bộ bản ghi trước khi khôi phục.
        restore_data: list[tuple[models.Model, models.Model]] = []

        policy = self._flow1_get_closed_lost_policy()

        for lead in self:
            if lead.type != "opportunity":
                raise UserError(
                    "Chức năng Flow 1 chỉ khôi phục Opportunity."
                )

            if lead._flow1_get_current_code() != LeadStageCode.LOST:
                raise UserError(
                    "Chỉ được khôi phục Opportunity đang ở trạng thái Lost."
                )

            previous_stage = lead.flow1_previous_stage_id

            if not previous_stage or not previous_stage.exists():
                raise UserError(
                    "Không tìm thấy giai đoạn trước khi Lost. "
                    "Không thể khôi phục tự động."
                )

            previous_code = lead._flow1_get_stage_code(
                previous_stage
            )

            try:
                restored_code = policy.restore(
                    LeadStageCode.LOST,
                    previous_code,
                )
            except ValueError as error:
                raise UserError(str(error)) from error

            if restored_code not in (
                LeadStageCode.NEW,
                LeadStageCode.QUALIFIED,
                LeadStageCode.PROPOSITION,
            ):
                raise UserError(
                    "Giai đoạn khôi phục không hợp lệ."
                )

            restore_data.append((lead, previous_stage))

        # Khôi phục từng bản ghi sau khi đã xác thực.
        for lead, previous_stage in restore_data:
            super(CrmLeadFlow1, lead).write({
                "stage_id": previous_stage.id,
            })

            super(CrmLeadFlow1, lead).action_restore()

            # Xóa thông tin giai đoạn lưu tạm sau khi Restore.
            super(CrmLeadFlow1, lead).write({
                "flow1_previous_stage_id": False,
            })

        return True

    def action_flow1_restore(self) -> bool:
        """Giữ tên action cũ để tương thích với giao diện tùy chỉnh."""

        return self.action_restore()
