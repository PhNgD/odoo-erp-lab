"""Hằng số và Enum dùng chung cho cả 5 Main Flow của erp_crm_student."""

from enum import Enum

SCORE_MIN = 0.0
SCORE_MAX = 100.0
MEDIUM_PRIORITY_MIN = 40.0
HIGH_PRIORITY_MIN = 70.0


class PriorityTier(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class DuplicateStatus(str, Enum):
    PENDING = "pending"
    MERGED = "merged"
    IGNORED = "ignored"


class LeadStageCode(str, Enum):
    NEW = "new"
    QUALIFIED = "qualified"
    PROPOSITION = "proposition"
    WON = "won"
    LOST = "lost"


class UserRoleScope(str, Enum):
    SALESPERSON = "salesperson"
    MANAGER = "manager"
