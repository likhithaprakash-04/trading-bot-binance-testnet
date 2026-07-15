"""
Demo/smoke-test script -- NOT part of the deliverable app.

Mocks BinanceFuturesTestnetClient.place_order so the full
validate -> build params -> log -> print flow can be exercised
without real API credentials. Used only to sanity-check the app and
to produce example log entries.
"""

import sys
from unittest.mock import patch

sys.path.insert(0, ".")

from bot.client import BinanceFuturesTestnetClient
from bot.orders import place_order
from bot.validators import validate_order_args

MOCK_MARKET_RESPONSE = {
    "orderId": 3654321987,
    "symbol": "BTCUSDT",
    "status": "FILLED",
    "side": "BUY",
    "type": "MARKET",
    "executedQty": "0.010",
    "avgPrice": "64815.20",
}

MOCK_LIMIT_RESPONSE = {
    "orderId": 3654321988,
    "symbol": "BTCUSDT",
    "status": "NEW",
    "side": "SELL",
    "type": "LIMIT",
    "executedQty": "0.000",
    "avgPrice": "0.00000",
}


class FakeInnerClient:
    """Stand-in for python-binance's Client -- only what client.py touches."""

    def __init__(self):
        self.FUTURES_URL = ""
        self._next_response = None

    def futures_create_order(self, **params):
        return self._next_response


def fake_init(self, api_key, api_secret):
    from bot.logging_config import get_logger
    self._client = FakeInnerClient()
    self.logger = get_logger(__name__)


with patch.object(BinanceFuturesTestnetClient, "__init__", fake_init):
    client = BinanceFuturesTestnetClient("demo_key", "demo_secret")

    client._client._next_response = MOCK_MARKET_RESPONSE
    order = validate_order_args("BTCUSDT", "BUY", "MARKET", "0.01")
    place_order(client, order)

    client._client._next_response = MOCK_LIMIT_RESPONSE
    order = validate_order_args("BTCUSDT", "SELL", "LIMIT", "0.01", price="65200")
    place_order(client, order)

print("Demo complete. See logs/trading_bot.log for the generated log entries.")
