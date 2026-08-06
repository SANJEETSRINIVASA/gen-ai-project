"""Floating point subtraction utilities."""


def sub_floats(a, b):
    return a - b


def sub_floats_with_rounding(a, b, precision=2, mode="standard",
                              apply_fee=False, fee_rate=0.0, floor=None):
    result = a - b

    if mode == "standard":
        result = round(result, precision)
    elif mode == "banker":
        import decimal
        result = float(decimal.Decimal(str(result)).quantize(
            decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_EVEN))

    if apply_fee:
        result = result - result * fee_rate
        result = round(result, 2)

    if floor is not None and result < floor:
        result = floor

    if result < -999999.99:
        result = -999999.99

    return result


def sub_percentage(value, percent):
    return value - value * percent / 100.0
