"""Unit tests for Flow 5 - Reporting & Analytics (KAN-16)."""

import unittest
from datetime import date

from services.constants import PriorityTier, Stage
from services.flow5_reporting import (
    AICalibrationReport,
    LostReasonReport,
    PipelineFunnelReport,
    ReportFilter,
)


class TestFlow5Reporting(unittest.TestCase):
    def setUp(self) -> None:
        self.sample_records = [
            {
                "id": 1,
                "user_id": 1,
                "team_id": 10,
                "stage": Stage.WON,
                "expected_revenue": 1000.0,
                "ai_priority": PriorityTier.HIGH,
                "created_at": date(2026, 1, 5),
                "date_closed": date(2026, 1, 10),
            },
            {
                "id": 2,
                "user_id": 1,
                "team_id": 10,
                "stage": Stage.LOST,
                "lost_reason": "Price too high",
                "ai_priority": PriorityTier.LOW,
                "created_at": date(2026, 1, 6),
                "date_closed": date(2026, 1, 12),
            },
            {
                "id": 3,
                "user_id": 2,
                "team_id": 10,
                "stage": Stage.PROPOSITION,
                "expected_revenue": 500.0,
                "ai_priority": PriorityTier.MEDIUM,
                "created_at": date(2026, 1, 7),
            },
            {
                "id": 4,
                "user_id": 3,
                "team_id": 20,
                "stage": Stage.WON,
                "expected_revenue": 2500.0,
                "ai_priority": 3,  # legacy int HIGH
                "created_at": date(2026, 1, 8),
                "date_closed": date(2026, 1, 15),
            },
            {
                "id": 5,
                "user_id": 3,
                "team_id": 20,
                "stage": Stage.LOST,
                "lost_reason": "No budget",
                "ai_priority": 2,  # legacy int MEDIUM
                "created_at": date(2026, 1, 9),
                "date_closed": date(2026, 1, 18),
            },
        ]

    # --- 3 test được khôi phục ---
    def test_empty_pipeline(self) -> None:
        rf = ReportFilter(user_id=1, role="salesperson")
        res = PipelineFunnelReport(rf).generate([])
        self.assertEqual(res["report_type"], "pipeline_funnel")
        self.assertEqual(res["total"], 0)
        self.assertEqual(res["win_rate"], 0.0)
        self.assertEqual(res["total_won_revenue"], 0.0)

    def test_empty_lost_and_ai(self) -> None:
        rf = ReportFilter(user_id=1, role="salesperson")
        lost_res = LostReasonReport(rf).generate([])
        ai_res = AICalibrationReport(rf).generate([])
        self.assertEqual(lost_res["report_type"], "lost_reason")
        self.assertEqual(lost_res["total_lost"], 0)
        self.assertEqual(lost_res["reasons"], {})
        self.assertEqual(ai_res["report_type"], "ai_calibration")
        self.assertEqual(ai_res["total"], 0)
        self.assertEqual(ai_res["accuracy"], 0.0)

    def test_salesperson_no_all_team(self) -> None:
        rf = ReportFilter(user_id=1, role="salesperson", scope_all_team=True)
        with self.assertRaises(PermissionError):
            PipelineFunnelReport(rf)

    # --- Test quyền Manager (bug team_id=None & scope_all_team=False vs True) ---
    def test_manager_default_self_only_when_no_team_and_not_all_team(self) -> None:
        rf = ReportFilter(
            user_id=1,
            role="manager",
            team_id=None,
            requested_user_id=None,
            scope_all_team=False,
        )
        res = PipelineFunnelReport(rf).generate(self.sample_records)
        # Chỉ thấy bản ghi id=1 và id=2 của chính user_id=1
        self.assertEqual(res["total"], 2)
        self.assertEqual(res["won_count"], 1)

    def test_manager_scope_all_team_true(self) -> None:
        rf = ReportFilter(user_id=1, role="manager", scope_all_team=True)
        res = PipelineFunnelReport(rf).generate(self.sample_records)
        self.assertEqual(res["total"], 5)
        self.assertEqual(res["won_count"], 2)

    def test_manager_team_id_filters_team_even_if_scope_all_team_true(self) -> None:
        rf = ReportFilter(user_id=1, role="manager", team_id=20, scope_all_team=True)
        res = PipelineFunnelReport(rf).generate(self.sample_records)
        self.assertEqual(res["total"], 2)

    # --- Test AICalibrationReport ngưỡng MEDIUM, ngưỡng lỗi, legacy int ---
    def test_ai_calibration_medium_threshold_and_legacy_int(self) -> None:
        rf = ReportFilter(user_id=1, role="manager", scope_all_team=True)
        res = AICalibrationReport(rf, high_priority_threshold=PriorityTier.MEDIUM).generate(
            self.sample_records
        )
        # Closed records: id=1 (HIGH, won->TP), id=2 (LOW, lost->TN),
        # id=4 (int 3=HIGH, won->TP), id=5 (int 2=MEDIUM, lost->FP)
        self.assertEqual(res["report_type"], "ai_calibration")
        self.assertEqual(res["threshold"], PriorityTier.MEDIUM)
        self.assertEqual(res["total"], 4)
        self.assertEqual(res["tp"], 2)
        self.assertEqual(res["tn"], 1)
        self.assertEqual(res["fp"], 1)
        self.assertEqual(res["fn"], 0)

    def test_ai_calibration_invalid_threshold(self) -> None:
        rf = ReportFilter(user_id=1, role="salesperson")
        with self.assertRaises(ValueError):
            AICalibrationReport(rf, high_priority_threshold="urgent")

    # --- Test biên validation cho bool / 0 / -1 ---
    def test_invalid_team_id_and_requested_user_id_values(self) -> None:
        for bad_val in (True, False, 0, -1):
            with self.assertRaises(ValueError):
                ReportFilter(user_id=1, role="manager", team_id=bad_val).validate()
            with self.assertRaises(ValueError):
                ReportFilter(user_id=1, role="manager", requested_user_id=bad_val).validate()


if __name__ == "__main__":
    unittest.main()