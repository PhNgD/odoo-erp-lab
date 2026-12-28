
import unittest

from services.flow1_pipeline import (
    OpportunityStatus,
    StandardPipelinePolicy,
    ClosedLostPolicy,
)


class TestFlow1Pipeline(unittest.TestCase):

    def setUp(self):
        self.standard_policy = StandardPipelinePolicy()
        self.lost_policy = ClosedLostPolicy()

    # Test 1: Chuyển từ NEW sang QUALIFIED
    def test_valid_stage_transition(self):
        result = self.standard_policy.can_transition(
            OpportunityStatus.NEW,
            OpportunityStatus.QUALIFIED
        )
        self.assertTrue(result)

    # Test 2: Không cho chuyển từ NEW thẳng sang PROPOSITION
    def test_invalid_stage_transition(self):
        result = self.standard_policy.can_transition(
            OpportunityStatus.NEW,
            OpportunityStatus.PROPOSITION
        )
        self.assertFalse(result)

    # Test 3: Không chấp nhận giai đoạn không tồn tại
    def test_invalid_stage_name(self):
        result = self.standard_policy.can_transition(
            "UNKNOWN",
            OpportunityStatus.QUALIFIED
        )
        self.assertFalse(result)

    # Test 4: Đóng Lost khi có lý do
    def test_mark_lost_with_reason(self):
        result = self.lost_policy.mark_lost(
            OpportunityStatus.QUALIFIED,
            1
        )
        self.assertEqual(result, OpportunityStatus.LOST)

    # Test 5: Đóng Lost khi thiếu lý do
    def test_mark_lost_without_reason(self):
        with self.assertRaises(ValueError):
            self.lost_policy.mark_lost(
                OpportunityStatus.QUALIFIED,
                None
            )

    # Test 6: Không cho chuyển trực tiếp từ Lost sang giai đoạn khác
    def test_cannot_transition_from_lost(self):
        result = self.lost_policy.can_transition(
            OpportunityStatus.LOST,
            OpportunityStatus.NEW
        )
        self.assertFalse(result)

    # Test 7: Khôi phục cơ hội về giai đoạn trước
    def test_restore_opportunity(self):
        result = self.lost_policy.restore(
            OpportunityStatus.PROPOSITION
        )
        self.assertEqual(
            result,
            OpportunityStatus.PROPOSITION
        )

    # Test 8: Không cho khôi phục về giai đoạn không hợp lệ
    def test_restore_invalid_stage(self):
        with self.assertRaises(ValueError):
            self.lost_policy.restore("UNKNOWN")

    # Test 9: Không cho đóng Thắng từ NEW
    def test_cannot_mark_won_from_new(self):
        self.assertFalse(
            self.lost_policy.can_transition(
                OpportunityStatus.NEW,
                OpportunityStatus.WON
            )
        )

    # Test 10: Cho phép đóng Thắng từ PROPOSITION
    def test_mark_won_from_proposition(self):
        self.assertTrue(
            self.lost_policy.can_transition(
                OpportunityStatus.PROPOSITION,
                OpportunityStatus.WON
            )
        )


if __name__ == "__main__":
    unittest.main()
