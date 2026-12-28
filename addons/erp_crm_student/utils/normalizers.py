"""Chuẩn hóa dữ liệu liên hệ, dùng chung cho cả nhóm (thuần Python)."""

from __future__ import annotations

import re
import unicodedata

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_phone(value: str | None) -> str | None:
    """'+84 912-345-678' -> '0912345678'. Trả None nếu không dùng được."""
    if not isinstance(value, str):
        return None
    raw = value.strip()
    if not raw or re.search(r"[^0-9+\s().\-]", raw):
        return None
    has_plus = raw.startswith("+")
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("00"):
        digits, has_plus = digits[2:], True
    # Mã quốc gia Việt Nam -> số 0 đầu
    if digits.startswith("84") and (has_plus or len(digits) == 11):
        digits, has_plus = "0" + digits[2:].lstrip("0"), False
    if not 9 <= len(digits) <= 15:
        return None
    return "+" + digits if has_plus else digits


def normalize_email(value: str | None) -> str | None:
    """Bỏ khoảng trắng hai đầu, viết thường. Trả None nếu sai định dạng."""
    if not isinstance(value, str):
        return None
    email = value.strip().lower()
    return email if _EMAIL_RE.match(email) else None


def remove_vietnamese_accents(value: str) -> str:
    """'Nguyễn Đức' -> 'Nguyen Duc' (chạy đúng cả Unicode dựng sẵn và tổ hợp)."""
    decomposed = unicodedata.normalize("NFD", value)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return plain.replace("đ", "d").replace("Đ", "D")


def normalize_name(value: str | None) -> str | None:
    """Bỏ dấu, viết thường, bỏ ký tự thừa, gộp khoảng trắng."""
    if not isinstance(value, str):
        return None
    text = remove_vietnamese_accents(value).casefold()
    text = " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())
    return text or None
