from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount: Decimal) -> Decimal:
    """Calculate a 3% transfer fee with a minimum of $2.00."""
    percentage_fee = amount * Decimal("0.03")

    fee = max(percentage_fee, Decimal("2.00"))

    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)