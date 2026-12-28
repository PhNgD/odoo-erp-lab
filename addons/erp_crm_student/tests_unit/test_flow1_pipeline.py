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

    # 1. QT chuyển giai đoạn thông thường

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

    def test_backward_transition_is_blocked(self):
        self.assertFalse(
            self.standard_policy.can_transition(
                LeadStageCode.PROPOSITION,
                LeadStageCode.QUALIFIED,
            )
        )

    def test_same_stage_transition_is_blocked(self):
        self.assertFalse(
            self.standard_policy.can_transition(
                LeadStageCode.QUALIFIED,
                LeadStageCode.QUALIFIED,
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

    # 2. QT đóng Thắng

    def test_mark_won_from_proposition(self):
        result = self.closed_lost_policy.mark_won(
            LeadStageCode.PROPOSITION
        )
        self.assertEqual(result, LeadStageCode.WON)

    def test_mark_won_from_invalid_stages_is_rejected(self):
        invalid_stages = [
            LeadStageCode.NEW,
            LeadStageCode.QUALIFIED,
            LeadStageCode.WON,
            LeadStageCode.LOST,
        ]

        for stage in invalid_stages:
            with self.subTest(stage=stage):
                with self.assertRaises(ValueError):
                    self.closed_lost_policy.mark_won(stage)

    # 3. QT đóng Mất

    def test_mark_lost_with_reason(self):
        result = self.closed_lost_policy.mark_lost(
            LeadStageCode.QUALIFIED,
            lost_reason_id=1,
        )
        self.assertEqual(result, LeadStageCode.LOST)

    def test_mark_lost_from_new_is_allowed(self):
        result = self.closed_lost_policy.mark_lost(
            LeadStageCode.NEW,
            lost_reason_id=1,
        )
        self.assertEqual(result, LeadStageCode.LOST)

    def test_mark_lost_from_proposition_is_allowed(self):
        result = self.closed_lost_policy.mark_lost(
            LeadStageCode.PROPOSITION,
            lost_reason_id=1,
        )
        self.assertEqual(result, LeadStageCode.LOST)

    def test_mark_lost_from_won_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_lost(
                LeadStageCode.WON,
                lost_reason_id=1,
            )

    def test_mark_lost_without_reason_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_lost(
                LeadStageCode.QUALIFIED,
                lost_reason_id=None,
            )

    def test_mark_lost_with_invalid_reason_is_rejected(self):
        invalid_reasons = [0, -1, True, "   "]

        for reason_id in invalid_reasons:
            with self.subTest(reason_id=reason_id):
                with self.assertRaises(ValueError):
                    self.closed_lost_policy.mark_lost(
                        LeadStageCode.QUALIFIED,
                        lost_reason_id=reason_id,
                    )

    def test_mark_lost_from_invalid_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.mark_lost(
                "invalid",
                lost_reason_id=1,
            )

    # 4. QT không chuyển tiếp từ trạng thái đã đóng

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

    def test_closed_lost_policy_valid_transitions(self):
        valid_transitions = [
            (LeadStageCode.NEW, LeadStageCode.QUALIFIED),
            (LeadStageCode.QUALIFIED, LeadStageCode.PROPOSITION),
            (LeadStageCode.PROPOSITION, LeadStageCode.WON),
            (LeadStageCode.NEW, LeadStageCode.LOST),
            (LeadStageCode.QUALIFIED, LeadStageCode.LOST),
            (LeadStageCode.PROPOSITION, LeadStageCode.LOST),
        ]

        for current, target in valid_transitions:
            with self.subTest(current=current, target=target):
                self.assertTrue(
                    self.closed_lost_policy.can_transition(
                        current,
                        target,
                    )
                )

    def test_closed_lost_policy_invalid_transitions(self):
        invalid_transitions = [
            (LeadStageCode.NEW, LeadStageCode.PROPOSITION),
            (LeadStageCode.QUALIFIED, LeadStageCode.WON),
            (LeadStageCode.WON, LeadStageCode.NEW),
            (LeadStageCode.LOST, LeadStageCode.NEW),
            (LeadStageCode.PROPOSITION, LeadStageCode.QUALIFIED),
            (LeadStageCode.QUALIFIED, LeadStageCode.QUALIFIED),
        ]

        for current, target in invalid_transitions:
            with self.subTest(current=current, target=target):
                self.assertFalse(
                    self.closed_lost_policy.can_transition(
                        current,
                        target,
                    )
                )

    # 5. QT khôi phục

    def test_restore_to_valid_stage(self):
        result = self.closed_lost_policy.restore(
            LeadStageCode.LOST,
            LeadStageCode.PROPOSITION,
        )
        self.assertEqual(result, LeadStageCode.PROPOSITION)

    def test_restore_from_non_lost_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                LeadStageCode.QUALIFIED,
                LeadStageCode.PROPOSITION,
            )

    def test_restore_with_none_current_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                None,
                LeadStageCode.PROPOSITION,
            )

    def test_restore_with_none_previous_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                LeadStageCode.LOST,
                None,
            )

    def test_restore_with_invalid_previous_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                LeadStageCode.LOST,
                "invalid",
            )

    def test_restore_with_invalid_current_stage_is_rejected(self):
        with self.assertRaises(ValueError):
            self.closed_lost_policy.restore(
                "invalid",
                LeadStageCode.PROPOSITION,
            )

    # 6. QT không cho phép xóa cứng

    def test_hard_delete_is_not_allowed(self):
        self.assertFalse(
            self.closed_lost_policy.can_hard_delete()
        )

    # 7. Kiểm tra cấu hình thứ tự giai đoạn

    def test_stage_order_contains_three_open_stages(self):
        self.assertEqual(len(STAGE_ORDER), 3)


if __name__ == "__main__":
    unittest.main()