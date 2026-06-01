"""
Input validators for CLI arguments.

Each function is designed to be used directly as the `type=` parameter in
argparse.add_argument() calls. They raise argparse.ArgumentTypeError with
clear, human-readable messages on invalid input.
"""

import argparse
import re


def validate_symbol(symbol: str) -> str:
    """
    Validate a trading symbol.

    Rules:
        - Must be a non-empty string.
        - Must contain only alphanumeric characters (A-Z, 0-9).
        - Returned in uppercase.

    Args:
        symbol (str): Raw symbol string from the CLI.

    Returns:
        str: Validated, uppercased symbol.

    Raises:
        argparse.ArgumentTypeError: If the symbol is empty or contains
                                    non-alphanumeric characters.
    """
    symbol = symbol.strip()
    if not symbol:
        raise argparse.ArgumentTypeError("Symbol must not be empty.")
    if not re.fullmatch(r"[A-Za-z0-9]+", symbol):
        raise argparse.ArgumentTypeError(
            f"Invalid symbol '{symbol}': only alphanumeric characters are allowed "
            "(e.g. BTCUSDT, ETHUSDT)."
        )
    return symbol.upper()


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Accepted values (case-insensitive): "BUY", "SELL".

    Args:
        side (str): Raw side string from the CLI.

    Returns:
        str: "BUY" or "SELL".

    Raises:
        argparse.ArgumentTypeError: If the value is not "BUY" or "SELL".
    """
    normalised = side.strip().upper()
    if normalised not in ("BUY", "SELL"):
        raise argparse.ArgumentTypeError(
            f"Invalid side '{side}': must be 'BUY' or 'SELL' (case-insensitive)."
        )
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Accepted values (case-insensitive): "MARKET", "LIMIT".

    Args:
        order_type (str): Raw order type string from the CLI.

    Returns:
        str: "MARKET" or "LIMIT".

    Raises:
        argparse.ArgumentTypeError: If the value is not "MARKET" or "LIMIT".
    """
    normalised = order_type.strip().upper()
    if normalised not in ("MARKET", "LIMIT"):
        raise argparse.ArgumentTypeError(
            f"Invalid order type '{order_type}': must be 'MARKET' or 'LIMIT' "
            "(case-insensitive)."
        )
    return normalised


def validate_quantity(quantity: str) -> float:
    """
    Validate the order quantity.

    Rules:
        - Must be parseable as a float.
        - Must be strictly positive (> 0).

    Args:
        quantity (str): Raw quantity string from the CLI.

    Returns:
        float: Validated positive quantity.

    Raises:
        argparse.ArgumentTypeError: If the value is not a positive float.
    """
    try:
        value = float(quantity)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError(
            f"Invalid quantity '{quantity}': must be a numeric value (e.g. 0.01, 1.5)."
        )
    if value <= 0:
        raise argparse.ArgumentTypeError(
            f"Invalid quantity '{quantity}': must be greater than zero."
        )
    return value


def validate_price(price: str, order_type: str) -> float | None:
    """
    Validate the order price against the chosen order type.

    Rules:
        - LIMIT orders: price is required and must be a positive float.
        - MARKET orders: price must be None (forbidden in CLI, but this
          function accepts None to allow programmatic calls without price).

    Args:
        price (str | None): Raw price string from the CLI, or None.
        order_type (str): Validated order type ("MARKET" or "LIMIT").

    Returns:
        float | None: Validated positive price for LIMIT orders, or None
                      for MARKET orders.

    Raises:
        argparse.ArgumentTypeError: On validation failure.
    """
    order_type = order_type.upper()

    if order_type == "MARKET":
        if price is not None:
            raise argparse.ArgumentTypeError(
                "Price must not be specified for MARKET orders."
            )
        return None

    # LIMIT branch — price is mandatory.
    if price is None:
        raise argparse.ArgumentTypeError(
            "Price is required for LIMIT orders (use --price <value>)."
        )
    try:
        value = float(price)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError(
            f"Invalid price '{price}': must be a numeric value (e.g. 95000, 29500.50)."
        )
    if value <= 0:
        raise argparse.ArgumentTypeError(
            f"Invalid price '{price}': must be greater than zero."
        )
    return value
