"""Unit tests cho Flow 5 Reporting."""

from datetime import date, datetime
import unittest

from addons.erp_crm_student.services.flow5_reporting import (
    AICalibrationReport,
    LeadStageCode,
    LostReasonReport,
    PipelineFunnelReport,
    PriorityTier,
    ReportFilter,
    UserRoleScope,
)


def _sample_records():
    return [
        {
            "id": 1,
            "user_id": 10,
            "team_id": 1,
            "stage": LeadStageCode.WON,
            "created_date": date(2026, 12, 1),
            "closed_date": date(2026, 12, 5),
            "lost_reason": None,
            "ai_priority": PriorityTier.HIGH,
        },
        {
            "id": 2,
            "user_id": 10,
            "team_id": 1,
            "stage": LeadStageCode.LOST,
            "created_date": date(2026, 12, 2),
            "closed_date": date(2026, 12, 6),
            "lost_reason": "  Giá cao  ",
            "ai_priority": PriorityTier.LOW,
        },
        {
            "id": 3,
            "user_id": 10,
            "team_id": 1,
            "stage": LeadStageCode.LOST,
            "created_date": date(2026, 12, 3),
            "closed_date": date(2026, 12, 7),
            "lost_reason": "   ",
            "ai_priority": PriorityTier.HIGH,
        },
        {
            "id": 4,
            "user_id": 10,
            "team_id": 1,
            "stage": LeadStageCode.QUALIFIED,
            "created_date": date(2026, 12, 8),
            "closed_date": None,
            "lost_reason": None,
            "ai_priority": PriorityTier.MEDIUM,
        },
        {
            "id": 5,
            "user_id": 20,
            "team_id": 2,
            "stage": LeadStageCode.WON,
            "created_date": date(2026, 12, 5),
            "closed_date": date(2026, 12, 10),
            "lost_reason": None,
            "ai_priority": PriorityTier.MEDIUM,
        },
    ]


class TestReportFilterValidation(unittest.TestCase):
    def test_invalid_date_range(self):
        with self.assertRaises(ValueError):
            ReportFilter(date(2026, 12, 10), date(2026, 12, 1), 10, UserRoleScope.SALESPERSON).validate()

    def test_datetime_rejected(self):
        with self.assertRaises(TypeError):
            ReportFilter(datetime(2026, 12, 1, 0, 0), date(2026, 12, 10), 10, UserRoleScope.SALESPERSON).validate()

    def test_bool_and_non_positive_ids_rejected(self):
        for bad_id in (0, -1, True, False):
            with self.assertRaises(ValueError):
                ReportFilter(date(2026, 12, 1), date(2026, 12, 10), bad_id, UserRoleScope.SALESPERSON).validate()

    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            ReportFilter(date(2026, 12, 1), date(2026, 12, 10), 10, "admin").validate()


class TestAccessAndBoundaries(unittest.TestCase):
    def test_salesperson_self_view_allowed(self):
        f = ReportFilter(
            date(2026, 12, 1),
            date(2026, 12, 31),
            user_id=10,
            role=UserRoleScope.SALESPERSON,
            requested_user_id=10,
        )
        res = PipelineFunnelReport(f).generate(_sample_records())
        self.assertEqual(res["won_count"], 1)
        self.assertEqual(res["lost_count"], 2)
        self.assertEqual(res["open_count"], 1)
        self.assertEqual(res["total_leads"], 4)
        self.assertEqual(res["total_closed"], 3)
        self.assertEqual(res["win_rate"], 33.33)
        self.assertEqual(res["loss_rate"], 66.67)
        self.assertEqual(res["conversion_rate"], 25.0)

    def test_salesperson_cannot_view_other_user(self):
        f = ReportFilter(
            date(2026, 12, 1),
            date(2026, 12, 31),
            user_id=10,
            role=UserRoleScope.SALESPERSON,
            requested_user_id=20,
        )
        with self.assertRaises(PermissionError):
            PipelineFunnelReport(f).generate(_sample_records())

    def test_manager_scope_team_and_filter_single_user(self):
        f = ReportFilter(
            date(2026, 12, 1),
            date(2026, 12, 31),
            user_id=99,
            team_id=1,
            role=UserRoleScope.MANAGER,
            requested_user_id=20,  # thuộc team 2 khác team 1
            scope_all_team=False,
        )
        res = PipelineFunnelReport(f).generate(_sample_records())
        self.assertEqual(res["total_leads"], 0)

    def test_date_boundary_exact_and_outside_one_day(self):
        # Đúng ngày biên 2026-12-05 -> có bản ghi id=1
        f_exact = ReportFilter(date(2026, 12, 5), date(2026, 12, 5), 10, UserRoleScope.SALESPERSON)
        self.assertEqual(PipelineFunnelReport(f_exact).generate(_sample_records())["won_count"], 1)

        # Ngoài biên 1 ngày 2026-12-04 -> không có bản ghi đóng ngày 5
        f_out = ReportFilter(date(2026, 12, 4), date(2026, 12, 4), 10, UserRoleScope.SALESPERSON)
        self.assertEqual(PipelineFunnelReport(f_out).generate(_sample_records())["total_closed"], 0)


class TestLostReasonReport(unittest.TestCase):
    def test_strip_and_blank_reasons(self):
        f = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 10, UserRoleScope.SALESPERSON)
        res = LostReasonReport(f).generate(_sample_records())
        self.assertEqual(res["total_lost"], 2)
        self.assertEqual(
            res["distribution"],
            [
                {"reason": "Chưa rõ lý do", "count": 1, "percentage": 50.0},
                {"reason": "Giá cao", "count": 1, "percentage": 50.0},
            ],
        )


class TestAICalibrationReport(unittest.TestCase):
    def test_string_tiers_and_ignore_open_or_none(self):
        records = _sample_records() + [
            {
                "id": 6,
                "user_id": 10,
                "team_id": 1,
                "stage": LeadStageCode.WON,
                "closed_date": date(2026, 12, 9),
                "ai_priority": None,
            }
        ]
        f = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 10, UserRoleScope.SALESPERSON)
        res = AICalibrationReport(f, high_priority_threshold=PriorityTier.HIGH).generate(records)
        # id=1: high & won -> TP; id=2: low & lost -> TN; id=3: high & lost -> FP
        # id=4 (open), id=6 (ai_priority=None) bị bỏ qua
        self.assertEqual(res["total_evaluated"], 3)
        self.assertEqual(res["tp"], 1)
        self.assertEqual(res["fp"], 1)
        self.assertEqual(res["tn"], 1)
        self.assertEqual(res["fn"], 0)
        self.assertEqual(res["accuracy"], 66.67)
        self.assertEqual(res["precision"], 50.0)
        self.assertEqual(res["recall"], 100.0)


if __name__ == "__main__":
    unittest.main()