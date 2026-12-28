
from abc import ABC, abstractmethod
from enum import Enum


class OpportunityStatus(str, Enum):
    """Các trạng thái dùng chung cho Flow 1."""

    NEW = "NEW"
    QUALIFIED = "QUALIFIED"
    PROPOSITION = "PROPOSITION"
    WON = "WON"
    LOST = "LOST"


# Thứ tự các giai đoạn trong Pipeline
STAGE_ORDER = {
    OpportunityStatus.NEW: 1,
    OpportunityStatus.QUALIFIED: 2,
    OpportunityStatus.PROPOSITION: 3,
}


class BaseStagePolicy(ABC):
    """Lớp trừu tượng quy định cách kiểm tra chuyển giai đoạn."""

    # Corresponds to BaseStagePolicy.can_transition()
    @abstractmethod
    def can_transition(self, current_stage, target_stage):
        pass

    # Corresponds to BaseStagePolicy.validate_transition()
    def validate_transition(self, current_stage, target_stage):
        if not self.can_transition(current_stage, target_stage):
            raise ValueError(
                f"Chuyển giai đoạn không hợp lệ: "
                f"{current_stage} -> {target_stage}"
            )

        return True

class StandardPipelinePolicy(BaseStagePolicy):
    """Quy tắc chuyển đổi giữa các giai đoạn Pipeline."""

    # Corresponds to StandardPipelinePolicy.can_transition()
    def can_transition(self, current_stage, target_stage):

        try:
            current = OpportunityStatus(current_stage)
            target = OpportunityStatus(target_stage)
        except (ValueError, TypeError):
            return False

        # Chỉ cho phép chuyển giữa các giai đoạn thông thường
        if current not in STAGE_ORDER or target not in STAGE_ORDER:
            return False

        # Chỉ được chuyển sang giai đoạn kế tiếp
        return STAGE_ORDER[target] == STAGE_ORDER[current] + 1

    # Corresponds to StandardPipelinePolicy.validate_transition()
    def validate_transition(self, current_stage, target_stage):
        return super().validate_transition(
            current_stage, target_stage
        )

class ClosedLostPolicy(StandardPipelinePolicy):
    """Xử lý đóng và khôi phục Opportunity Won/Lost."""

    # Corresponds to ClosedLostPolicy.can_transition()
    def can_transition(self, current_stage, target_stage):
        try:
            current = OpportunityStatus(current_stage)
            target = OpportunityStatus(target_stage)
        except (ValueError, TypeError):
            return False

        # Chỉ cho phép đóng Thắng từ PROPOSITION
        if target == OpportunityStatus.WON:
            return current == OpportunityStatus.PROPOSITION

        # Cho phép đóng Lost từ các giai đoạn đang xử lý
        if target == OpportunityStatus.LOST:
            return current in STAGE_ORDER

        # Không cho chuyển tiếp từ trạng thái đã đóng
        if current in (OpportunityStatus.WON, OpportunityStatus.LOST):
            return False

        return super().can_transition(current, target)

    # Corresponds to ClosedLostPolicy.mark_lost()
    def mark_lost(self, current_stage, lost_reason_id):
        try:
            current = OpportunityStatus(current_stage)
        except (ValueError, TypeError):
            raise ValueError("Giai đoạn hiện tại không hợp lệ")

        if current not in STAGE_ORDER:
            raise ValueError("Giai đoạn hiện tại không hợp lệ")

        if lost_reason_id is None or str(lost_reason_id).strip() == "":
            raise ValueError("Phải nhập lost_reason_id khi đóng Lost")

        return OpportunityStatus.LOST

    # Corresponds to ClosedLostPolicy.restore()
    def restore(self, previous_stage):
        try:
            stage = OpportunityStatus(previous_stage)
        except (ValueError, TypeError):
            raise ValueError("Giai đoạn khôi phục không hợp lệ")

        if stage not in STAGE_ORDER:
            raise ValueError(
                "Chỉ được khôi phục về giai đoạn Pipeline hợp lệ"
            )

        return stage
