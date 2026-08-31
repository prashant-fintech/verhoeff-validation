"""Tests for the Aadhaar layer.

All test numbers are SYNTHETIC: generated here from arbitrary bases
with a computed check digit. No real Aadhaar numbers appear in this
repository.
"""

import pytest

from aadhaar import (
    REASON_BAD_FIRST_DIGIT,
    REASON_CHECKSUM_FAILED,
    REASON_NOT_NUMERIC,
    REASON_OK,
    REASON_WRONG_LENGTH,
    mask,
    normalise,
    validate_aadhaar,
)
from verhoeff import generate_check_digit


def synthetic_aadhaar(base_11_digits: str) -> str:
    """Build a structurally valid 12-digit number for testing."""
    assert len(base_11_digits) == 11
    return base_11_digits + str(generate_check_digit(base_11_digits))


def test_synthetic_number_passes():
    number = synthetic_aadhaar("23412341234")
    is_valid, reason = validate_aadhaar(number)
    assert is_valid
    assert reason == REASON_OK


def test_formatted_input_is_normalised():
    number = synthetic_aadhaar("98765432109")
    formatted = f"{number[:4]} {number[4:8]} {number[8:]}"
    is_valid, reason = validate_aadhaar(formatted)
    assert is_valid
    assert reason == REASON_OK


def test_corrupted_digit_fails_checksum():
    number = synthetic_aadhaar("23412341234")
    last = number[-1]
    corrupted = number[:-1] + ("0" if last != "0" else "1")
    is_valid, reason = validate_aadhaar(corrupted)
    assert not is_valid
    assert reason == REASON_CHECKSUM_FAILED


def test_wrong_length_rejected():
    is_valid, reason = validate_aadhaar("2341234123")
    assert not is_valid
    assert reason == REASON_WRONG_LENGTH


def test_leading_zero_and_one_rejected():
    for bad_first in ("0", "1"):
        base = bad_first + "3412341234"
        number = base + str(generate_check_digit(base))
        is_valid, reason = validate_aadhaar(number)
        assert not is_valid
        assert reason == REASON_BAD_FIRST_DIGIT


def test_non_numeric_rejected():
    is_valid, reason = validate_aadhaar("2341-ABCD-1234")
    assert not is_valid
    assert reason == REASON_NOT_NUMERIC


def test_mask_keeps_only_last_four():
    number = synthetic_aadhaar("23412341234")
    masked = mask(number)
    assert masked == f"XXXX XXXX {number[-4:]}"
    assert number[:8] not in masked


def test_normalise_strips_spaces_and_hyphens():
    assert normalise(" 2341 2341-2341 ") == "234123412341"
