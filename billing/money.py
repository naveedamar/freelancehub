from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def rounded(amount):
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def totals(lines, rate):
    if not 0 <= rate <= 100:
        raise ValueError("Tax must be between 0 and 100%.")
    subtotal = Decimal("0.00")
    for quantity, price in lines:
        if quantity <= 0 or price < 0:
            raise ValueError("Use a positive quantity and a non-negative price.")
        subtotal += rounded(quantity * price)
    tax = rounded(subtotal * rate / 100)
    return subtotal, tax, subtotal + tax


def status(balance, due, today):
    if balance == 0:
        return "Paid"
    return "Overdue" if due < today else "Pending"
