from __future__ import annotations

from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    pass


def normalize_symbol(symbol: str) -> str:
    cleaned = symbol.strip().upper()
    if not cleaned:
        raise ValidationError("symbol is required")
    if not cleaned.endswith("USDT"):
        raise ValidationError("only USDT-M symbols are supported, for example BTCUSDT")
    if not cleaned.replace("USDT", "").isalnum():
        raise ValidationError("symbol must contain only letters/numbers, for example BTCUSDT")
    return cleaned


def normalize_side(side: str) -> str:
    cleaned = side.strip().upper()
    if cleaned not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return cleaned


def normalize_order_type(order_type: str) -> str:
    cleaned = order_type.strip().upper()
    if cleaned not in VALID_ORDER_TYPES:
        raise ValidationError("order type must be MARKET or LIMIT")
    return cleaned


def parse_positive_decimal(value: str, field_name: str) -> str:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid number") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")

    return format(decimal_value.normalize(), "f")


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str]:
    normalized_type = normalize_order_type(order_type)

    validated = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": parse_positive_decimal(quantity, "quantity"),
    }

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        validated["price"] = parse_positive_decimal(price, "price")
    elif price is not None:
        raise ValidationError("price is only allowed for LIMIT orders")

    return validated
