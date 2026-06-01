"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
    # Market BUY
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

    # Limit SELL
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient
from bot.exceptions import BinanceAPIError, NetworkError
from bot.logging_config import setup_logger
from bot.orders import place_order_with_output
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger()


def build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=(
            "Binance Futures Testnet (USDT-M) trading bot.\n"
            "Places MARKET or LIMIT orders via the REST API."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.01\n"
            "  python cli.py --symbol BTCUSDT --side SELL --type LIMIT  --quantity 0.01 --price 95000\n"
        ),
    )

    parser.add_argument(
        "--symbol",
        required=True,
        type=validate_symbol,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT.",
    )
    parser.add_argument(
        "--side",
        required=True,
        type=validate_side,
        metavar="SIDE",
        help="Order side: BUY or SELL (case-insensitive).",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        type=validate_order_type,
        metavar="TYPE",
        help="Order type: MARKET or LIMIT (case-insensitive).",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=validate_quantity,
        metavar="QTY",
        help="Order quantity (positive float), e.g. 0.01.",
    )
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        metavar="PRICE",
        help="Limit price (positive float). Required for LIMIT, forbidden for MARKET.",
    )

    return parser


def main() -> int:
    """
    Main entry point.

    Returns:
        int: 0 on success, 1 on any error.
    """
    # ── Parse CLI arguments (must come first so --help always works) ─────
    parser = build_parser()
    args = parser.parse_args()

    # ── Load environment variables ────────────────────────────────────────
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print(
            "❌  Missing API credentials.\n"
            "    Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
        )
        logger.error("BINANCE_API_KEY or BINANCE_API_SECRET not set in environment.")
        return 1

    # Validate price against order type *after* both values are known.
    try:
        price = validate_price(args.price, args.order_type)
    except argparse.ArgumentTypeError as exc:
        parser.error(str(exc))
        return 1  # parser.error() exits, but this satisfies type checkers.

    # ── Initialise client and place order ────────────────────────────────
    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)

        place_order_with_output(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=price,
        )
        return 0

    except BinanceAPIError as exc:
        logger.error("BinanceAPIError: %s", exc)
        return 1

    except NetworkError as exc:
        logger.error("NetworkError: %s", exc)
        return 1

    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user.")
        logger.warning("Execution interrupted by user (KeyboardInterrupt).")
        return 1


if __name__ == "__main__":
    sys.exit(main())
