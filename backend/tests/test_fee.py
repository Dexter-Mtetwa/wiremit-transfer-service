from decimal import Decimal

import pytest

from app.services.fee import calculate_fee


@pytest.mark.parametrize(
    ("amount", "expected_fee"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_calculate_fee(amount: str, expected_fee: str) -> None:
    assert calculate_fee(Decimal(amount)) == Decimal(expected_fee)