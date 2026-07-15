"""
Binance Futures Testnet / Demo Trading client wrapper.

Wraps python-binance's Client, points it at Binance's USDS-M Futures
Demo Trading REST API, and centralizes error handling / logging for
all outbound API calls so the rest of the app never talks to
python-binance directly.

Note: Binance has been migrating the old web-based
testnet.binancefuture.com interface toward an integrated "Demo
Trading" feature on binance.com, backed by a new base URL
(demo-fapi.binance.com). The base URL below defaults to the current
endpoint but can be overridden via the BINANCE_FUTURES_BASE_URL
environment variable without touching code, in case Binance changes
it again.
"""

import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

from bot.logging_config import get_logger

logger = get_logger(__name__)

FUTURES_TESTNET_URL = os.environ.get("BINANCE_FUTURES_BASE_URL", "https://demo-fapi.binance.com")


class TradingBotError(Exception):
    """Base exception for all trading-bot-specific errors."""


class APIConnectionError(TradingBotError):
    """Raised when the Binance API cannot be reached (network issues)."""


class APIRequestError(TradingBotError):
    """Raised when Binance rejects a request (bad params, auth, etc.)."""


class BinanceFuturesTestnetClient:
    """
    Thin wrapper around python-binance's Client, pointed at Binance's
    USDS-M Futures Demo Trading (testnet) base URL.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise TradingBotError(
                "API key/secret not set. Export BINANCE_TESTNET_API_KEY and "
                "BINANCE_TESTNET_API_SECRET (generated from Binance's Demo Trading "
                "API Key Management page), or pass --api-key/--api-secret."
            )
        try:
            self._client = Client(api_key, api_secret, testnet=True)
            # Ensure we are pointed at the Futures demo/testnet base URL
            # regardless of the library version's built-in default.
            self._client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"
            logger.info("Initialized Binance Futures Demo/Testnet client (base_url=%s)", FUTURES_TESTNET_URL)
        except Exception as exc:  # noqa: BLE001 - surfacing as a bot-level error
            logger.error("Failed to initialize Binance client: %s", exc)
            raise APIConnectionError(f"Could not initialize Binance client: {exc}") from exc

    def ping(self) -> bool:
        """Basic connectivity/auth check against the futures testnet."""
        try:
            logger.info("REQUEST | futures_ping")
            self._client.futures_ping()
            logger.info("RESPONSE | futures_ping | OK")
            return True
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("ERROR | futures_ping | %s", exc)
            raise APIConnectionError(f"Could not reach Binance Futures Testnet: {exc}") from exc

    def place_order(self, **params) -> dict:
        """
        Place an order on Binance Futures Testnet.

        Accepts the same keyword arguments as
        python-binance's `futures_create_order` (symbol, side, type,
        quantity, price, timeInForce, stopPrice, etc.).
        """
        logger.info("REQUEST | futures_create_order | params=%s", params)
        try:
            response = self._client.futures_create_order(**params)
            logger.info("RESPONSE | futures_create_order | response=%s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("ERROR | futures_create_order | code=%s msg=%s", getattr(exc, "code", None), exc)
            raise APIRequestError(f"Binance rejected the order: {exc}") from exc
        except BinanceRequestException as exc:
            logger.error("ERROR | futures_create_order | network/request error: %s", exc)
            raise APIConnectionError(f"Network/request error while placing order: {exc}") from exc
        except Exception as exc:  # noqa: BLE001 - last-resort safety net
            logger.error("ERROR | futures_create_order | unexpected error: %s", exc)
            raise TradingBotError(f"Unexpected error while placing order: {exc}") from exc

    def get_order_status(self, symbol: str, order_id: int) -> dict:
        """Fetch the current status of a previously placed order."""
        logger.info("REQUEST | futures_get_order | symbol=%s order_id=%s", symbol, order_id)
        try:
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.info("RESPONSE | futures_get_order | response=%s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("ERROR | futures_get_order | %s", exc)
            raise APIRequestError(f"Could not fetch order status: {exc}") from exc