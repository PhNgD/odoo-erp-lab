"""Unit test thuần Python cho Flow 3 (CRM-AI-01)."""

import json
import unittest

from services.constants import PriorityTier
from services.flow3_scoring import (
    LeadFeatures,
    MLScorer,
    RuleBasedScorer,
    ScoringError,
)


class _FakeMLModel:
    def __init__(self, prob_win: float) -> None:
        self._prob_win = prob_win

    def predict_proba(self, rows):
        return [[1.0 - self._prob_win, self._prob_win] for _ in rows]


class TestFlow3Scoring(unittest.TestCase):
    def setUp(self) -> None:
        self.scorer = RuleBasedScorer()

    def test_full_qualified_lead_scores_100_high(self) -> None:
        lead = LeadFeatures(1, 50000.0, True, True, True)
        result = self.scorer.score(lead)
        self.assertEqual(result.score, 100.0)
        self.assertEqual(result.priority_tier, PriorityTier.HIGH)
        self.assertTrue(result.eligible_for_outreach)
        self.assertEqual(len(result.reasons), 4)

    def test_empty_lead_scores_0_low_and_blocks_outreach(self) -> None:
        lead = LeadFeatures(2, 0.0, False, False, False)
        result = self.scorer.score(lead)
        self.assertEqual(result.score, 0.0)
        self.assertEqual(result.priority_tier, PriorityTier.LOW)
        self.assertFalse(result.eligible_for_outreach)
        self.assertEqual(len(result.reasons), 1)
        self.assertIn("QT5", result.reasons[0])

    def test_default_weights_exact_high_boundary_70(self) -> None:
        lead = LeadFeatures(3, 0.0, True, True, True)
        result = self.scorer.score(lead)
        self.assertEqual(result.score, 70.0)
        self.assertEqual(result.priority_tier, PriorityTier.HIGH)

    def test_tier_boundaries_39_40_69_70(self) -> None:
        custom = RuleBasedScorer(
            {"revenue": 39.0, "email": 1.0, "phone": 29.0, "consent": 1.0}
        )
        cases = [
            (LeadFeatures(10, 1000.0, False, False, False), 39.0, PriorityTier.LOW),
            (LeadFeatures(11, 1000.0, True, False, False), 40.0, PriorityTier.MEDIUM),
            (LeadFeatures(12, 1000.0, True, True, False), 69.0, PriorityTier.MEDIUM),
            (LeadFeatures(13, 1000.0, True, True, True), 70.0, PriorityTier.HIGH),
        ]
        for lead, exp_score, exp_tier in cases:
            with self.subTest(lead_id=lead.lead_id):
                res = custom.score(lead)
                self.assertEqual(res.score, exp_score)
                self.assertEqual(res.priority_tier, exp_tier)

    def test_clamping_upper_bound_100(self) -> None:
        custom = RuleBasedScorer(
            {"revenue": 60.0, "email": 30.0, "phone": 30.0, "consent": 30.0}
        )
        res = custom.score(LeadFeatures(20, 5000.0, True, True, True))
        self.assertEqual(res.score, 100.0)
        self.assertEqual(res.priority_tier, PriorityTier.HIGH)

    def test_negative_revenue_and_non_finite_raise_error(self) -> None:
        for bad_rev in (-1.0, float("nan"), float("inf"), True):
            with self.subTest(bad_rev=bad_rev):
                with self.assertRaises(ScoringError):
                    self.scorer.score(LeadFeatures(30, bad_rev, True, True, True))

    def test_invalid_lead_id_and_non_bool_raise_error(self) -> None:
        with self.assertRaises(ScoringError):
            self.scorer.score(LeadFeatures(0, 100.0, True, True, True))
        with self.assertRaises(ScoringError):
            self.scorer.score(LeadFeatures(True, 100.0, True, True, True))  # type: ignore[arg-type]
        with self.assertRaises(ScoringError):
            self.scorer.score(LeadFeatures(31, 100.0, "yes", True, True))  # type: ignore[arg-type]

    def test_invalid_weights_configuration_raises_error(self) -> None:
        bad_configs = [
            {"revenue": 50.0},
            {"revenue": 10.0, "email": 10.0, "phone": 10.0, "consent": -1.0},
            {"revenue": 0.0, "email": 0.0, "phone": 0.0, "consent": 0.0},
            {"revenue": 10.0, "email": 10.0, "phone": 10.0, "consent": 10.0, "extra": 5.0},
        ]
        for cfg in bad_configs:
            with self.subTest(cfg=cfg):
                with self.assertRaises(ScoringError):
                    RuleBasedScorer(cfg)

    def test_weights_encapsulation_returns_copy(self) -> None:
        w = self.scorer.weights
        w["revenue"] = 999.0
        self.assertEqual(self.scorer.weights["revenue"], 30.0)

    def test_ml_scorer_polymorphism_and_guards(self) -> None:
        lead = LeadFeatures(40, 10000.0, True, True, False)
        with self.assertRaises(ScoringError):
            MLScorer(model=None).score(lead)

        res = MLScorer(model=_FakeMLModel(0.75), version="ml-test-v1").score(lead)
        self.assertEqual(res.score, 75.0)
        self.assertEqual(res.priority_tier, PriorityTier.HIGH)
        self.assertFalse(res.eligible_for_outreach)
        self.assertEqual(res.scorer_version, "ml-test-v1")

        with self.assertRaises(ScoringError):
            MLScorer(model=_FakeMLModel(1.2)).score(lead)

    def test_score_batch_handles_empty_and_multiple(self) -> None:
        self.assertEqual(self.scorer.score_batch([]), [])
        leads = [
            LeadFeatures(50, 0.0, False, False, False),
            LeadFeatures(51, 5000.0, True, True, True),
        ]
        results = self.scorer.score_batch(leads)
        self.assertEqual([r.score for r in results], [0.0, 100.0])

    def test_to_log_dict_serializes_for_db(self) -> None:
        res = self.scorer.score(LeadFeatures(60, 1000.0, True, False, True))
        payload = res.to_log_dict()
        self.assertEqual(payload["lead_id"], 60)
        self.assertEqual(payload["priority_tier"], "high")
        self.assertEqual(payload["scorer_version"], "rule-v1.0")
        self.assertTrue(payload["eligible_for_outreach"])
        self.assertEqual(len(json.loads(payload["reasons_json"])), 3)


if __name__ == "__main__":
    unittest.main()
