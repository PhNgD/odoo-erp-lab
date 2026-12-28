"""Flow 2 (P2) - Kiểm soát consent (QT5) và phát hiện lead trùng (CRM-AI-02)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass, replace

from .constants import DuplicateStatus, UserRoleScope

try:  # khi chạy trong Odoo
    from ..utils.normalizers import normalize_email, normalize_name, normalize_phone
except ImportError:  # khi chạy unit test thuần Python
    from utils.normalizers import normalize_email, normalize_name, normalize_phone


class DedupError(ValueError):
    """Dữ liệu hoặc thao tác không hợp lệ."""


@dataclass(frozen=True)
class LeadRecord:
    lead_id: int
    name: str | None = None
    phone: str | None = None
    email: str | None = None
    consent_granted: bool = False  # mặc định là CHƯA đồng ý


@dataclass(frozen=True)
class DuplicateAlert:
    source_lead_id: int
    matched_lead_id: int
    similarity_score: float
    match_rule: str
    status: DuplicateStatus = DuplicateStatus.PENDING
    resolution_note: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.status, DuplicateStatus):
            raise DedupError(f"status không hợp lệ: {self.status!r}")
        for lead_id in (self.source_lead_id, self.matched_lead_id):
            if type(lead_id) is not int or lead_id <= 0:
                raise DedupError("lead_id phai la so nguyen duong.")
        score = self.similarity_score
        if type(score) not in (int, float) or not 0 <= score <= 1:
            raise DedupError("similarity_score phai nam trong [0, 1].")
        if self.source_lead_id == self.matched_lead_id:
            raise DedupError("source_lead_id phai khac matched_lead_id.")


@dataclass(frozen=True)
class DedupResult:
    blocked: bool
    alerts: tuple[DuplicateAlert, ...] = ()
    reason: str = ""


class BaseDuplicateMatcher(ABC):
    """Khung chung: kiểm tra consent, lọc ứng viên. Lớp con chỉ lo so khớp."""

    def find_matches(
        self, source: LeadRecord, candidates: Iterable[LeadRecord]
    ) -> DedupResult:
        self._validate(source)
        if source.consent_granted is not True:
            return DedupResult(blocked=True, reason="QT5: chua co dong y")

        alerts: list[DuplicateAlert] = []
        seen = {source.lead_id}  # chặn tự so chính mình
        for candidate in candidates:
            self._validate(candidate)
            if candidate.lead_id in seen or candidate.consent_granted is not True:
                continue
            seen.add(candidate.lead_id)
            found = self._compare(source, candidate)
            if found is not None:
                score, rule = found
                alerts.append(
                    DuplicateAlert(source.lead_id, candidate.lead_id, score, rule)
                )
        alerts.sort(key=lambda a: (-a.similarity_score, a.matched_lead_id))
        return DedupResult(blocked=False, alerts=tuple(alerts))

    @staticmethod
    def _validate(lead: LeadRecord) -> None:
        if type(lead.lead_id) is not int or lead.lead_id <= 0:
            raise DedupError("lead_id phai la so nguyen duong.")

    @abstractmethod
    def _compare(self, a: LeadRecord, b: LeadRecord) -> tuple[float, str] | None:
        """Trả (điểm, tên luật) nếu nghi trùng, ngược lại None."""


def _exact_keys(a: LeadRecord, b: LeadRecord) -> list[str]:
    keys = []
    for label, func, left, right in (
        ("email", normalize_email, a.email, b.email),
        ("phone", normalize_phone, a.phone, b.phone),
    ):
        key = func(left)
        if key is not None and key == func(right):
            keys.append(label)
    return keys


class ExactDuplicateMatcher(BaseDuplicateMatcher):
    """Trùng email hoặc SĐT sau chuẩn hóa."""

    def _compare(self, a: LeadRecord, b: LeadRecord) -> tuple[float, str] | None:
        keys = _exact_keys(a, b)
        return (1.0, "exact_" + "_".join(keys)) if keys else None


def jaro_winkler(a: str, b: str) -> float:
    """Độ giống nhau của hai chuỗi, từ 0.0 đến 1.0."""
    if a == b:
        return 1.0
    if not a or not b:
        return 0.0
    window = max(max(len(a), len(b)) // 2 - 1, 0)
    used = [False] * len(b)
    matched_a = []
    for i, char in enumerate(a):
        for j in range(max(0, i - window), min(len(b), i + window + 1)):
            if not used[j] and b[j] == char:
                used[j] = True
                matched_a.append(char)
                break
    m = len(matched_a)
    if m == 0:
        return 0.0
    matched_b = [c for c, is_used in zip(b, used) if is_used]
    swaps = sum(x != y for x, y in zip(matched_a, matched_b)) / 2
    jaro = (m / len(a) + m / len(b) + (m - swaps) / m) / 3
    prefix = 0
    for x, y in zip(a[:4], b[:4]):
        if x != y:
            break
        prefix += 1
    return jaro + prefix * 0.1 * (1 - jaro)


def _phone_similarity(a: str | None, b: str | None) -> float:
    """0.9 nếu chỉ sai đúng 1 chữ số, hoặc đảo 2 chữ số kề nhau."""
    if not a or not b or len(a) != len(b):
        return 0.0
    diff = [i for i in range(len(a)) if a[i] != b[i]]
    if len(diff) == 1:
        return 0.9
    if len(diff) == 2 and diff[1] == diff[0] + 1:
        i, j = diff
        if a[i] == b[j] and a[j] == b[i]:
            return 0.9
    return 0.0


class FuzzyDuplicateMatcher(BaseDuplicateMatcher):
    """Tên gần giống VÀ có thêm một bằng chứng liên hệ gần giống."""

    # Ngưỡng baseline (Leader chốt tạm), tune lại khi có tập nhãn
    def __init__(self, name_min: float = 0.90, contact_min: float = 0.85) -> None:
        if any(
            type(value) not in (int, float) or not 0 < value <= 1
            for value in (name_min, contact_min)
        ):
            raise DedupError("Nguong phai nam trong (0, 1].")
        self._name_min = name_min
        self._contact_min = contact_min

    def _compare(self, a: LeadRecord, b: LeadRecord) -> tuple[float, str] | None:
        if _exact_keys(a, b):
            return None  # phần của ExactDuplicateMatcher
        name_a, name_b = normalize_name(a.name), normalize_name(b.name)
        if not name_a or not name_b:
            return None
        name_score = jaro_winkler(name_a, name_b)
        if name_score < self._name_min:
            return None

        contact = _phone_similarity(normalize_phone(a.phone), normalize_phone(b.phone))
        email_a, email_b = normalize_email(a.email), normalize_email(b.email)
        if email_a and email_b:
            local_a, domain_a = email_a.split("@")
            local_b, domain_b = email_b.split("@")
            if domain_a == domain_b:  # khác domain thì không phải bằng chứng
                contact = max(contact, jaro_winkler(local_a, local_b))
        if contact < self._contact_min:
            return None  # chỉ giống tên thì không đủ (KAN-11)
        return round(0.6 * name_score + 0.4 * contact, 4), "fuzzy_name_contact"


def resolve_alert(
    alert: DuplicateAlert,
    new_status: DuplicateStatus,
    role: UserRoleScope,
    note: str = "",
) -> DuplicateAlert:
    """pending -> merged (chỉ Manager) hoặc ignored (bắt buộc lý do)."""
    if alert.status is not DuplicateStatus.PENDING:
        raise DedupError("Canh bao da duoc xu ly.")
    if not isinstance(new_status, DuplicateStatus):
        raise DedupError(f"new_status không hợp lệ: {new_status!r}")
    if not isinstance(role, UserRoleScope):
        raise DedupError(f"role không hợp lệ: {role!r}")
    if new_status not in (DuplicateStatus.MERGED, DuplicateStatus.IGNORED):
        raise DedupError("Trang thai moi phai la merged hoac ignored.")
    if new_status is DuplicateStatus.MERGED and role is not UserRoleScope.MANAGER:
        raise DedupError("Chi Manager duoc duyet gop.")
    if not isinstance(role, UserRoleScope):
        raise DedupError("Vai tro khong hop le.")
    reason = note.strip() if isinstance(note, str) else ""
    if new_status is DuplicateStatus.IGNORED and not reason:
        raise DedupError("Bo qua canh bao phai ghi ly do.")
    return replace(alert, status=new_status, resolution_note=reason)
