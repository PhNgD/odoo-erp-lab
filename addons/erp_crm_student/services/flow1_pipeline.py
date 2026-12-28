
from abc import ABC, abstractmethod
from services.constants import LeadStageCode

# Thứ tự các giai đoạn thông thường trong Pipeline.
STAGE_ORDER = {
    LeadStageCode.NEW: 1,
    LeadStageCode.QUALIFIED: 2,
    LeadStageCode.PROPOSITION: 3,
}


def normalize_stage(stage):
    """Chuyển giá trị đầu vào thành LeadStageCode."""
    try:
        return LeadStageCode(stage)
    except (ValueError, TypeError):
        return None


class BaseStagePolicy(ABC):
    """Lớp cơ sở định nghĩa quy tắc chuyển giai đoạn."""

    @abstractmethod
    def can_transition(self, current_stage, target_stage) -> bool:
        """Kiểm tra khả năng chuyển từ giai đoạn hiện tại sang giai đoạn mới."""
        pass

    def validate_transition(self, current_stage, target_stage) -> bool:
        """Kiểm tra và báo lỗi nếu chuyển giai đoạn không hợp lệ."""
        if not self.can_transition(current_stage, target_stage):
            raise ValueError(
                f"Không thể chuyển từ {current_stage} sang {target_stage}."
            )
        return True


class StandardPipelinePolicy(BaseStagePolicy):
    """Quy tắc chuyển giai đoạn thông thường."""

    def can_transition(self, current_stage, target_stage) -> bool:
        current = normalize_stage(current_stage)
        target = normalize_stage(target_stage)

        if current not in STAGE_ORDER or target not in STAGE_ORDER:
            return False

        return STAGE_ORDER[target] == STAGE_ORDER[current] + 1


class ClosedLostPolicy(StandardPipelinePolicy):
    """Quy tắc xử lý cơ hội Thắng, Mất và khôi phục."""

    def can_transition(self, current_stage, target_stage) -> bool:
        current = normalize_stage(current_stage)
        target = normalize_stage(target_stage)

        if current is None or target is None:
            return False

        # Không cho phép chuyển tiếp từ trạng thái đã đóng.
        if current in (LeadStageCode.WON, LeadStageCode.LOST):
            return False

        # Chỉ được đóng Thắng từ giai đoạn Proposition.
        if target == LeadStageCode.WON:
            return current == LeadStageCode.PROPOSITION

        # Được đóng Mất từ các giai đoạn chưa đóng.
        if target == LeadStageCode.LOST:
            return current in STAGE_ORDER

        return super().can_transition(current, target)

    def mark_won(self, current_stage) -> LeadStageCode:
        """Đóng Thắng khi cơ hội đang ở giai đoạn Proposition."""
        current = normalize_stage(current_stage)

        if not self.can_transition(current, LeadStageCode.WON):
            raise ValueError(
                "Chỉ được đóng Thắng khi cơ hội ở giai đoạn Proposition."
            )

        return LeadStageCode.WON

    def mark_lost(
        self,
        current_stage,
        lost_reason_id: int,
    ) -> LeadStageCode:
        """Đóng Mất; bắt buộc phải có lý do Lost."""
        current = normalize_stage(current_stage)

        if not self.can_transition(current, LeadStageCode.LOST):
            raise ValueError("Giai đoạn hiện tại không hợp lệ để đóng Mất.")

        if not lost_reason_id:
            raise ValueError("Bắt buộc phải chọn lý do Lost.")

        return LeadStageCode.LOST

    def restore(self, previous_stage) -> LeadStageCode:
        """Khôi phục về một giai đoạn hợp lệ trước khi đóng."""
        previous = normalize_stage(previous_stage)

        if previous not in STAGE_ORDER:
            raise ValueError("Giai đoạn khôi phục không hợp lệ.")

        return previous
