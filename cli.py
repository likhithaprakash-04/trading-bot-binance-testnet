"""
CLI entry point for the Simplified Trading Bot (Binance Futures Testnet).

Examples
--------
Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

Stop-limit order (bonus):
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT \\
        --quantity 0.01 --price 64000 --stop-price 64500

API credentials are read from the BINANCE_TESTNET_API_KEY /
BINANCE_TESTNET_API_SECRET environment variables by default, or can be
passed explicitly with --api-key / --api-secret.
"""

import argparse
import os
import sys

from bot.client import BinanceFuturesTestnetClient, TradingBotError
from bot.logging_config import get_logger
from bot.orders import place_order
from bot.validators import validate_order_args

logger = get_logger(__name__)


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET / LIMIT / STOP_LIMIT orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type", dest="order_type", required=True,
        help="MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", default=None, help="Required for LIMIT / STOP_LIMIT orders")
    parser.add_argument("--stop-price", dest="stop_price", default=None, help="Required for STOP_LIMIT orders")
    parser.add_argument(
        "--api-key", default=os.environ.get("BINANCE_TESTNET_API_KEY"),
        help="Binance Futures Testnet API key (defaults to BINANCE_TESTNET_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret", default=os.environ.get("BINANCE_TESTNET_API_SECRET"),
        help="Binance Futures Testnet API secret (defaults to BINANCE_TESTNET_API_SECRET env var)",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    # 1. Validate input up front, before touching the network.
    try:
        order = validate_order_args(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n[FAILED] Invalid input: {exc}\n")
        return 1

    # 2. Initialize client and place the order.
    try:
        client = BinanceFuturesTestnetClient(args.api_key, args.api_secret)
        place_order(client, order)
        print("[SUCCESS] Order placed successfully.\n")
        return 0
    except TradingBotError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n[FAILED] {exc}\n")
        return 1
    except Exception as exc:  # noqa: BLE001 - last-resort safety net for CLI
        logger.exception("Unexpected error")
        print(f"\n[FAILED] Unexpected error: {exc}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
