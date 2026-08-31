"""Aadhaar-specific structural validation on top of the Verhoeff core.

An Aadhaar number is 12 digits; the 12th is a Verhoeff check digit
over the first 11, and issued numbers never start with 0 or 1.

These checks prove a value is WELL-FORMED, not that UIDAI ever issued
it. A passing number can still be fabricated; a failing number is
certainly wrong — a typo, an OCR misread, or placeholder junk.

Aadhaar numbers are sensitive PII under the Aadhaar Act. Nothing in
this module should ever log or persist the raw value: reject reasons
are structured codes, and `mask` exists so quarantine tables and logs
carry only the last four digits.
"""

from verhoeff import validate as verhoeff_validate

AADHAAR_LENGTH = 12

# UIDAI does not issue numbers starting with 0 or 1.
VALID_FIRST_DIGITS = set("23456789")

# Structured reject reasons for the quarantine table.
REASON_OK = "ok"
REASON_NOT_NUMERIC = "not_numeric"
REASON_WRONG_LENGTH = "wrong_length"
REASON_BAD_FIRST_DIGIT = "bad_first_digit"
REASON_CHECKSUM_FAILED = "checksum_failed"


def normalise(raw: str) -> str:
    """Strip the formatting Aadhaar arrives with ("1234 5678 9012")."""
    without_spaces = raw.replace(" ", "")
    without_hyphens = without_spaces.replace("-", "")
    return without_hyphens.strip()


def validate_aadhaar(raw: str) -> tuple[bool, str]:
    """Structural validation. Returns (is_valid, reason_code).

    Each rule is checked in order and named, so the quarantine table
    can say exactly which rule a row broke.
    """
    candidate = normalise(raw)

    if not candidate.isdigit():
        return False, REASON_NOT_NUMERIC
    if len(candidate) != AADHAAR_LENGTH:
        return False, REASON_WRONG_LENGTH
    if candidate[0] not in VALID_FIRST_DIGITS:
        return False, REASON_BAD_FIRST_DIGIT
    if not verhoeff_validate(candidate):
        return False, REASON_CHECKSUM_FAILED
    return True, REASON_OK


def mask(raw: str) -> str:
    """The only form of an Aadhaar number that belongs in a log line."""
    candidate = normalise(raw)
    last_four = candidate[-4:]
    return f"XXXX XXXX {last_four}"
