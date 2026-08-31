"""Tests for the Verhoeff core.

The interesting tests are the sweeps: the algorithm's whole claim is
that EVERY single-digit error and EVERY adjacent transposition is
caught, so we test exactly that claim, exhaustively, on a sample of
generated numbers.
"""

import pytest

from verhoeff import compute_checksum, generate_check_digit, validate

# The standard worked example: the check digit for "236" is 3.
KNOWN_GOOD = "2363"


def test_known_good_number_validates():
    assert validate(KNOWN_GOOD)


def test_known_good_checksum_is_zero():
    assert compute_checksum(KNOWN_GOOD) == 0


def test_generate_matches_known_example():
    assert generate_check_digit("236") == 3


def test_non_digits_rejected():
    assert not validate("23a3")
    assert not validate("")
    assert not validate("7")


def sample_bases():
    """A spread of base numbers of varying lengths, incl. > 8 digits
    so the permutation table's cycle of 8 is exercised."""
    return [
        "236",
        "12345",
        "875948",
        "50000000",
        "123456789",
        "84736430954837",
        "99999999999",
        "20000000000",
    ]


@pytest.mark.parametrize("base", sample_bases())
def test_generated_check_digit_validates(base):
    check_digit = generate_check_digit(base)
    assert validate(base + str(check_digit))


@pytest.mark.parametrize("base", sample_bases())
def test_every_single_digit_error_is_caught(base):
    valid_number = base + str(generate_check_digit(base))
    for position in range(len(valid_number)):
        original_digit = valid_number[position]
        for wrong_digit in "0123456789":
            if wrong_digit == original_digit:
                continue
            corrupted = (
                valid_number[:position]
                + wrong_digit
                + valid_number[position + 1 :]
            )
            assert not validate(corrupted), (
                f"single-digit error not caught: {valid_number} -> {corrupted}"
            )


@pytest.mark.parametrize("base", sample_bases())
def test_every_adjacent_transposition_is_caught(base):
    valid_number = base + str(generate_check_digit(base))
    for position in range(len(valid_number) - 1):
        left, right = valid_number[position], valid_number[position + 1]
        if left == right:
            continue  # swapping equal digits changes nothing
        swapped = (
            valid_number[:position]
            + right
            + left
            + valid_number[position + 2 :]
        )
        assert not validate(swapped), (
            f"transposition not caught: {valid_number} -> {swapped}"
        )
