import unittest
from datetime import date
from services.flow5_reporting import (
    AICalibrationReport,
    LostReasonReport,
    PipelineFunnelReport,
    ReportFilter,
)


class TestFlow5Reporting(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"id": 1, "owner_id": 10, "team_id": 1, "stage": "won", "ai_priority": 3, "lost_reason": None, "closed_date": date(2026, 12, 10)},
            {"id": 2, "owner_id": 10, "team_id": 1, "stage": "lost", "ai_priority": 1, "lost_reason": "Giá cao", "closed_date": date(2026, 12, 12)},
            {"id": 3, "owner_id": 20, "team_id": 1, "stage": "lost", "ai_priority": 2, "lost_reason": "Chọn đối thủ", "closed_date": date(2026, 12, 15)},
            {"id": 4, "owner_id": 20, "team_id": 1, "stage": "won", "ai_priority": 2, "lost_reason": None, "closed_date": date(2026, 12, 20)},
        ]

    # 1. Tập rỗng -> tỷ lệ thắng = 0.0, không lỗi chia cho 0
    def test_empty_pipeline(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 10, "manager")
        res = PipelineFunnelReport(rf).generate([])
        self.assertEqual(res["win_rate"], 0.0)

    # 2. Tập rỗng cho báo cáo lý do mất & AI
    def test_empty_lost_and_ai(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 10, "manager")
        self.assertEqual(LostReasonReport(rf).generate([])["total_lost"], 0)
        self.assertEqual(AICalibrationReport(rf).generate([])["accuracy_rate"], 0.0)

    # 3. Ngày bắt đầu lớn hơn ngày kết thúc -> báo lỗi ValueError
    def test_reversed_dates(self):
        rf = ReportFilter(date(2026, 12, 31), date(2026, 12, 1), 1, 10, "manager")
        with self.assertRaises(ValueError):
            PipelineFunnelReport(rf).generate(self.records)

    # 4. Salesperson đòi xem toàn đội -> bị chặn PermissionError
    def test_salesperson_no_all_team(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 10, "salesperson", scope_all_team=True)
        with self.assertRaises(PermissionError):
            PipelineFunnelReport(rf).generate(self.records)

    # 5. Salesperson đòi xem người khác -> bị chặn PermissionError
    def test_salesperson_no_other_user(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 10, "salesperson", requested_user_id=20)
        with self.assertRaises(PermissionError):
            LostReasonReport(rf).generate(self.records)

    # 6. Salesperson chỉ thấy dữ liệu của mình
    def test_salesperson_own_data_only(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 10, "salesperson")
        res = PipelineFunnelReport(rf).generate(self.records)
        self.assertEqual(res["total_leads"], 2)

    # 7. Manager xem được toàn đội
    def test_manager_lost_reasons(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 99, "manager", scope_all_team=True)
        res = LostReasonReport(rf).generate(self.records)
        self.assertEqual(res["total_lost"], 2)

    # 8. Đối chiếu độ chính xác AI (3/4 = 75%)
    def test_ai_calibration(self):
        rf = ReportFilter(date(2026, 12, 1), date(2026, 12, 31), 1, 99, "manager", scope_all_team=True)
        res = AICalibrationReport(rf, high_priority_threshold=2).generate(self.records)
        self.assertEqual(res["accuracy_rate"], 75.0)


if __name__ == "__main__":
    unittest.main()