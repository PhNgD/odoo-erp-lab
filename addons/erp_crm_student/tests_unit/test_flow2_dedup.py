"""Unit test Flow 2. Toàn bộ dữ liệu là giả."""

import unicodedata
import unittest

from services.constants import DuplicateStatus, UserRoleScope
from services.flow2_dedup import (
    DedupError,
    DuplicateAlert,
    ExactDuplicateMatcher,
    FuzzyDuplicateMatcher,
    LeadRecord,
    resolve_alert,
)
from utils.normalizers import normalize_email, normalize_name, normalize_phone


def lead(lead_id, name="Khach Mau", phone=None, email=None, consent=True):
    return LeadRecord(lead_id, name, phone, email, consent)


class TestFlow2Dedup(unittest.TestCase):
    def test_phone_dirty_formats(self):
        for raw in ("0900 000 001", "0900-000-001", "0900.000.001",
                    "+84 900 000 001", "84900000001", "+84 (0) 900 000 001",
                    "0084900000001"):
            with self.subTest(raw=raw):
                self.assertEqual(normalize_phone(raw), "0900000001")
        for bad in (None, "", "abc", "123"):
            self.assertIsNone(normalize_phone(bad))

    def test_email_case_and_spaces(self):
        self.assertEqual(normalize_email("  An.Test@Example.COM "), "an.test@example.com")
        self.assertIsNone(normalize_email("khong-phai-email"))

    def test_vietnamese_name_accents_and_unicode_forms(self):
        composed = "  NGUYỄN   Đức-Anh "
        decomposed = unicodedata.normalize("NFD", composed)
        self.assertEqual(normalize_name(composed), "nguyen duc anh")
        self.assertEqual(normalize_name(decomposed), "nguyen duc anh")

    def test_exact_match(self):
        source = lead(1, phone="+84 900-000-001", email="A@example.com")
        other = lead(2, phone="0900000001", email="a@example.com")
        alert = ExactDuplicateMatcher().find_matches(source, [other]).alerts[0]
        self.assertEqual(alert.match_rule, "exact_email_phone")
        self.assertIs(alert.status, DuplicateStatus.PENDING)

    def test_missing_values_do_not_match(self):
        result = ExactDuplicateMatcher().find_matches(lead(1), [lead(2)])
        self.assertEqual(result.alerts, ())

    def test_fuzzy_match_with_and_without_accents(self):
        source = lead(1, "Trần Thị Bình", phone="0900000001")
        other = lead(2, "tran thi binh", phone="0900000002")
        alerts = FuzzyDuplicateMatcher().find_matches(source, [other]).alerts
        self.assertEqual(alerts[0].match_rule, "fuzzy_name_contact")

    def test_same_name_different_contact_is_not_duplicate(self):
        source = lead(1, "Lê Văn Mẫu", "0900000001", "mau.a@example.com")
        other = lead(2, "Le Van Mau", "0911222333", "xyz@example.com")
        result = FuzzyDuplicateMatcher().find_matches(source, [other])
        self.assertEqual(result.alerts, ())

    def test_consent_false_blocks_source_and_skips_candidate(self):
        matcher = ExactDuplicateMatcher()
        no = lead(1, phone="0900000001", consent=False)
        yes = lead(2, phone="0900000001")
        blocked = matcher.find_matches(no, [yes])
        self.assertTrue(blocked.blocked)
        self.assertEqual(blocked.alerts, ())
        self.assertEqual(matcher.find_matches(yes, [no]).alerts, ())

    def test_self_comparison_is_blocked(self):
        source = lead(1, phone="0900000001")
        self.assertEqual(
            ExactDuplicateMatcher().find_matches(source, [source]).alerts, ()
        )
        with self.assertRaises(DedupError):
            DuplicateAlert(1, 1, 1.0, "exact_phone")

    def test_resolve_alert_rules(self):
        alert = DuplicateAlert(1, 2, 1.0, "exact_phone")
        with self.assertRaises(DedupError):
            resolve_alert(alert, DuplicateStatus.MERGED, UserRoleScope.SALESPERSON)
        merged = resolve_alert(alert, DuplicateStatus.MERGED, UserRoleScope.MANAGER)
        with self.assertRaises(DedupError):
            resolve_alert(merged, DuplicateStatus.IGNORED, UserRoleScope.MANAGER)


if __name__ == "__main__":
    unittest.main()
