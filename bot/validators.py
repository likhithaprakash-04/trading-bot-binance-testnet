"""
Input validation helpers for the trading bot CLI.

Each function raises ValueError with a clear, user-facing message on
invalid input, and returns a normalized value on success.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

# Basic Binance USDT-M futures symbol pattern, e.g. BTCUSDT, ETHUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,17}USDT$")


def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValueError("Symbol is required (e.g. BTCUSDT).")
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected a USDT-margined pair, e.g. BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    if not side:
        raise ValueError("Side is required (BUY or SELL).")
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValueError("Order type is required (MARKET, LIMIT, or STOP_LIMIT).")
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")
    return quantity


def validate_price(price, required: bool) -> float:
    if price is None or price == "":
        if required:
            raise ValueError("Price is required for LIMIT and STOP_LIMIT orders.")
        return None
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got '{price}'.")
    if price <= 0:
        raise ValueError("Price must be greater than 0.")
    return price


def validate_stop_price(stop_price, required: bool) -> float:
    if stop_price is None or stop_price == "":
        if required:
            raise ValueError("Stop price is required for STOP_LIMIT orders.")
        return None
    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a number, got '{stop_price}'.")
    if stop_price <= 0:
        raise ValueError("Stop price must be greater than 0.")
    return stop_price


def validate_order_args(symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Validate a full set of order arguments together and return a
    normalized dict. Raises ValueError on the first invalid field.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)

    price_required = order_type in ("LIMIT", "STOP_LIMIT")
    price = validate_price(price, required=price_required)

    stop_price_required = order_type == "STOP_LIMIT"
    stop_price = validate_stop_price(stop_price, required=stop_price_required)

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }
