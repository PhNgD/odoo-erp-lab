"""Flow 3 (P3) - Chấm điểm tiềm năng Lead (CRM-AI-01)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
import json
import math
from typing import Any

from .constants import (
    HIGH_PRIORITY_MIN,
    MEDIUM_PRIORITY_MIN,
    SCORE_MAX,
    SCORE_MIN,
    PriorityTier,
)


class ScoringError(ValueError):
    """Lỗi dữ liệu đầu vào hoặc cấu hình mô hình chấm điểm."""


@dataclass(frozen=True)
class LeadFeatures:
    """Vector đặc trưng đầu vào dùng để chấm điểm một bản ghi crm.lead."""

    lead_id: int
    expected_revenue: float
    has_email: bool
    has_phone: bool
    consent_granted: bool


@dataclass(frozen=True)
class ScoringResult:
    """Kết quả chấm điểm và giải thích lý do để ghi vào erp_lead_score_log."""

    lead_id: int
    score: float
    priority_tier: PriorityTier
    scorer_version: str
    eligible_for_outreach: bool
    reasons: tuple[str, ...]

    def to_log_dict(self) -> dict[str, Any]:
        """Corresponds to ScoringResult.to_log_dict() -> dict."""
        return {
            "lead_id": self.lead_id,
            "score": self.score,
            "priority_tier": self.priority_tier.value,
            "scorer_version": self.scorer_version,
            "eligible_for_outreach": self.eligible_for_outreach,
            "reasons_json": json.dumps(list(self.reasons), ensure_ascii=False),
        }


class BaseLeadScorer(ABC):
    """Abstraction: hợp đồng chung cho mọi chiến lược chấm điểm Lead."""

    VERSION: str = "base-0.0"

    @abstractmethod
    def score(self, features: LeadFeatures) -> ScoringResult:
        """Corresponds to BaseLeadScorer.score(features) -> ScoringResult."""
        raise NotImplementedError

    def score_batch(self, items: Iterable[LeadFeatures]) -> list[ScoringResult]:
        """Corresponds to BaseLeadScorer.score_batch(items) -> list[ScoringResult]."""
        return [self.score(item) for item in items]

    def _validate_features(self, features: LeadFeatures) -> None:
        if not isinstance(features, LeadFeatures):
            raise ScoringError("features phai la doi tuong LeadFeatures.")
        if (
            isinstance(features.lead_id, bool)
            or not isinstance(features.lead_id, int)
            or features.lead_id <= 0
        ):
            raise ScoringError("lead_id phai la so nguyen duong.")
        if isinstance(features.expected_revenue, bool) or not isinstance(
            features.expected_revenue, (int, float)
        ):
            raise ScoringError("expected_revenue phai la so thuc hoac so nguyen.")
        if not math.isfinite(features.expected_revenue) or features.expected_revenue < 0:
            raise ScoringError("expected_revenue phai huu han va >= 0.")
        for field_name in ("has_email", "has_phone", "consent_granted"):
            if not isinstance(getattr(features, field_name), bool):
                raise ScoringError(f"{field_name} phai la kieu bool.")

    def _clamp_score(self, value: float) -> float:
        bounded = max(SCORE_MIN, min(SCORE_MAX, float(value)))
        return round(bounded, 2)

    def _to_tier(self, value: float) -> PriorityTier:
        if value >= HIGH_PRIORITY_MIN:
            return PriorityTier.HIGH
        if value >= MEDIUM_PRIORITY_MIN:
            return PriorityTier.MEDIUM
        return PriorityTier.LOW


class RuleBasedScorer(BaseLeadScorer):
    """Inheritance + Encapsulation: bộ chấm điểm theo trọng số minh bạch."""

    VERSION: str = "rule-v1.0"
    DEFAULT_WEIGHTS: dict[str, float] = {
        "revenue": 30.0,
        "email": 25.0,
        "phone": 25.0,
        "consent": 20.0,
    }

    def __init__(self, weights: Mapping[str, float] | None = None) -> None:
        source = self.DEFAULT_WEIGHTS if weights is None else weights
        if not isinstance(source, Mapping):
            raise ScoringError("weights phai la kieu Mapping.")
        if set(source.keys()) != set(self.DEFAULT_WEIGHTS.keys()):
            raise ScoringError(
                f"weights phai co dung cac khoa: {sorted(self.DEFAULT_WEIGHTS.keys())}."
            )
        normalized: dict[str, float] = {}
        for key, value in source.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ScoringError(f"Trong so '{key}' phai la so.")
            if not math.isfinite(value) or value < 0:
                raise ScoringError(f"Trong so '{key}' phai huu han va >= 0.")
            normalized[key] = float(value)
        if sum(normalized.values()) <= 0:
            raise ScoringError("Tong trong so phai lon hon 0.")
        self._weights = normalized

    @property
    def weights(self) -> dict[str, float]:
        """Trả bản sao để bảo vệ trạng thái nội bộ _weights."""
        return dict(self._weights)

    def score(self, features: LeadFeatures) -> ScoringResult:
        """Corresponds to RuleBasedScorer.score(features) -> ScoringResult."""
        self._validate_features(features)
        total = 0.0
        reasons: list[str] = []

        if features.expected_revenue > 0:
            total += self._weights["revenue"]
            reasons.append("Co doanh thu du kien")
        if features.has_email:
            total += self._weights["email"]
            reasons.append("Co email lien he")
        if features.has_phone:
            total += self._weights["phone"]
            reasons.append("Co so dien thoai")
        if features.consent_granted:
            total += self._weights["consent"]
            reasons.append("Da dong y lien he (QT5)")
        else:
            reasons.append("Chua co dong y lien he (QT5) - chua du dieu kien lien he")

        bounded = self._clamp_score(total)
        return ScoringResult(
            lead_id=features.lead_id,
            score=bounded,
            priority_tier=self._to_tier(bounded),
            scorer_version=self.VERSION,
            eligible_for_outreach=features.consent_granted,
            reasons=tuple(reasons),
        )


class MLScorer(BaseLeadScorer):
    """Polymorphism: khung cắm mô hình ML cục bộ (predict_proba)."""

    def __init__(self, model: Any | None = None, version: str = "ml-v1.0") -> None:
        self._model = model
        self.VERSION = version

    def score(self, features: LeadFeatures) -> ScoringResult:
        """Corresponds to MLScorer.score(features) -> ScoringResult."""
        self._validate_features(features)
        if self._model is None:
            raise ScoringError(
                "Chua nap mo hinh ML. Hay dung RuleBasedScorer hoac truyen model hop le."
            )

        vector = [
            float(features.expected_revenue),
            int(features.has_email),
            int(features.has_phone),
            int(features.consent_granted),
        ]
        try:
            proba_matrix = self._model.predict_proba([vector])
            prob = float(proba_matrix[0][1])
        except Exception as exc:
            raise ScoringError(f"Mo hinh ML tra ket qua khong hop le: {exc}") from exc

        if not math.isfinite(prob) or prob < 0.0 or prob > 1.0:
            raise ScoringError("Xac suat tu mo hinh ML phai nam trong doan [0, 1].")

        bounded = self._clamp_score(prob * 100.0)
        reasons = [f"Xac suat chuyen doi du doan: {prob:.2f}"]
        if not features.consent_granted:
            reasons.append("Chua co dong y lien he (QT5) - chua du dieu kien lien he")

        return ScoringResult(
            lead_id=features.lead_id,
            score=bounded,
            priority_tier=self._to_tier(bounded),
            scorer_version=self.VERSION,
            eligible_for_outreach=features.consent_granted,
            reasons=tuple(reasons),
        )
