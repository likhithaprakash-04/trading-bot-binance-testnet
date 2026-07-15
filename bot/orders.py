"""
Order placement logic.

Translates validated, normalized order arguments into Binance Futures
API parameters and calls the client wrapper. Kept separate from the
CLI so it can be reused (tests, other frontends, etc.).
"""

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import get_logger

logger = get_logger(__name__)


def build_order_params(order: dict) -> dict:
    """
    Convert a normalized order dict (from validators.validate_order_args)
    into kwargs for Binance's futures_create_order endpoint.
    """
    params = {
        "symbol": order["symbol"],
        "side": order["side"],
        "quantity": order["quantity"],
    }

    order_type = order["order_type"]

    if order_type == "MARKET":
        params["type"] = "MARKET"

    elif order_type == "LIMIT":
        params["type"] = "LIMIT"
        params["price"] = order["price"]
        params["timeInForce"] = "GTC"  # Good-Till-Cancelled

    elif order_type == "STOP_LIMIT":
        params["type"] = "STOP"
        params["price"] = order["price"]
        params["stopPrice"] = order["stop_price"]
        params["timeInForce"] = "GTC"

    else:
        raise ValueError(f"Unsupported order type: {order_type}")

    return params


def print_order_summary(order: dict) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol   : {order['symbol']}")
    print(f"  Side     : {order['side']}")
    print(f"  Type     : {order['order_type']}")
    print(f"  Quantity : {order['quantity']}")
    if order.get("price") is not None:
        print(f"  Price    : {order['price']}")
    if order.get("stop_price") is not None:
        print(f"  StopPrice: {order['stop_price']}")
    print("------------------------------\n")


def print_order_response(response: dict) -> None:
    print("--- Order Response ---")
    print(f"  Order ID     : {response.get('orderId')}")
    print(f"  Status       : {response.get('status')}")
    print(f"  Executed Qty : {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  Avg Price    : {avg_price}")
    print("-----------------------\n")


def place_order(client: BinanceFuturesTestnetClient, order: dict) -> dict:
    """
    Place a single order end-to-end: build params, log + print the
    request summary, call the API, log + print the response.

    Returns the raw API response dict on success. Raises
    bot.client.TradingBotError (or a subclass) on failure.
    """
    print_order_summary(order)
    params = build_order_params(order)

    logger.info(
        "Placing %s %s order for %s (qty=%s)",
        order["order_type"], order["side"], order["symbol"], order["quantity"],
    )

    response = client.place_order(**params)
    print_order_response(response)
    return response
