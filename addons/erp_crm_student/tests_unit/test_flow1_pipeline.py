import unittest

from services.constants import LeadStageCode
from services.flow1_pipeline import (
    STAGE_ORDER,
    StandardPipelinePolicy,
    ClosedLostPolicy,
)

class TestFlow1Pipeline(unittest.TestCase):
    """Kiểm thử các quy tắc chuyển trạng thái của Flow 1."""

    def setUp(self):
        self.standard_policy = StandardPipelinePolicy()
        self.closed_lost_policy = ClosedLostPolicy()

    # QT chuyển giai đoạn thông thường

    def test_new_to_qualified_is_allowed(self):
        self.assertTrue(
            self.standard_policy.can_transition(
                LeadStageCode.NEW,
                LeadStageCode.QUALIFIED,
            )
        )

    def test_qualified_to_proposition_is_allowed(self):
        self.assertTrue(
            self.standard_policy.can_transition(
                LeadStageCode.QUALIFIED,
                LeadStageCode.PROPOSITION,
            )
        )

    def test_new_to_proposition_is_blocked(self):
        self.assertFalse(
            self.standard_policy.can_transition(
                LeadStageCode.NEW,
                LeadStageCode.PROPOSITION,
            )
        )

    def test_invalid_stage_is_blocked(self):
        self.assertFalse(
            self.standard_policy.can_transition(
                "invalid",
                LeadStageCode.QUALIFIED,
            )
        )

    def test_validate_invalid_transition_raises_error(self):
        with self.assertRaises(ValueError):
            self.standard_policy.validate_transition(
                LeadStageCode.NEW,
                LeadStageCode.PROPOSITION,
            )

    # QT đóng Thắng

    def test_mark_won_from_proposition(self):
        result = self.closed_lost_policy.mark_won(
            LeadStageCode.PROPOSITION
        )
        self.assertEqual(result, LeadStageCode.WON)

    def test_mark_won_from_new_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_won(
                LeadStageCode.NEW
            )

    # QT đóng Thua

    def test_mark_lost_with_reason(self):
        result = self.closed_lost_policy.mark_lost(
            LeadStageCode.QUALIFIED,
            lost_reason_id=1,
        )
        self.assertEqual(result, LeadStageCode.LOST)

    def test_mark_lost_without_reason_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_lost(
                LeadStageCode.QUALIFIED,
                lost_reason_id=None,
            )

    def test_mark_lost_from_invalid_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_lost(
                LeadStageCode.LOST,
                lost_reason_id=1,
            )

    # QT không chuyển tiếp từ trạng thái đã đóng

    def test_won_cannot_transition_to_new(self):
        self.assertFalse(
            self.closed_lost_policy.can_transition(
                LeadStageCode.WON,
                LeadStageCode.NEW,
            )
        )

    def test_lost_cannot_transition_to_new(self):
        self.assertFalse(
            self.closed_lost_policy.can_transition(
                LeadStageCode.LOST,
                LeadStageCode.NEW,
            )
        )

    # QT khôi phục

    def test_restore_to_valid_stage(self):
        result = self.closed_lost_policy.restore(
            LeadStageCode.PROPOSITION
        )
        self.assertEqual(result, LeadStageCode.PROPOSITION)

    def test_restore_to_invalid_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                LeadStageCode.LOST
            )

    # Kiểm tra cấu hình thứ tự giai đoạn

    def test_stage_order_contains_three_open_stages(self):
        self.assertEqual(len(STAGE_ORDER), 3)


if __name__ == "__main__":
    unittest.main()
