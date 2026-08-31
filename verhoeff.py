"""Verhoeff check digit algorithm.

Jacobus Verhoeff, 1969. One appended check digit that detects every
single-digit error and every adjacent transposition. It manages this
where mod-10 schemes fail because it does its arithmetic in the
dihedral group D5 (the symmetries of a pentagon), where "multiplication"
is non-commutative: a*b != b*a, so swapped digits produce a different
result.

The three tables below ARE the algorithm. They are fixed constants,
published in 1969, and never change.
"""

# d[a][b]: the D5 group operation. Row a, column b.
# Note d[a][0] == a (0 is the identity) and the table is NOT symmetric.
MULTIPLICATION_TABLE = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]

# p[pos % 8][digit]: position-dependent permutation applied to each
# digit before it enters the group operation. Row 0 is the identity;
# row i is row 1 applied i times, and the cycle repeats every 8.
PERMUTATION_TABLE = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]

# inv[a]: the element that combines with a to give the identity,
# i.e. d[a][inv[a]] == 0. Used only when generating a check digit.
INVERSE_TABLE = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def compute_checksum(digits: str) -> int:
    """Fold the digits, rightmost first, through the D5 tables.

    Returns the final group element. A number whose last digit is a
    correct Verhoeff check digit folds to exactly 0.
    """
    checksum = 0
    for position_from_right, char in enumerate(reversed(digits)):
        digit = int(char)
        permuted_digit = PERMUTATION_TABLE[position_from_right % 8][digit]
        checksum = MULTIPLICATION_TABLE[checksum][permuted_digit]
    return checksum


def validate(number: str) -> bool:
    """True when `number` ends in a correct Verhoeff check digit."""
    if not number.isdigit():
        return False
    if len(number) < 2:
        return False
    return compute_checksum(number) == 0


def generate_check_digit(base: str) -> int:
    """The digit to append to `base` so the result validates.

    Appending a placeholder "0" first shifts every real digit into the
    position it will occupy in the finished number; the inverse table
    then names the one digit that folds the total back to the identity.
    """
    if not base.isdigit():
        raise ValueError(f"expected only digits, got {base!r}")
    checksum_with_placeholder = compute_checksum(base + "0")
    return INVERSE_TABLE[checksum_with_placeholder]
