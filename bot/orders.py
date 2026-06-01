"""
Order placement logic with rich terminal output.

Provides place_order_with_output(), which wraps BinanceClient.place_order()
with a pre-order summary block, a post-order ASCII table (via tabulate), and
structured logging at every step.
"""

from tabulate import tabulate

from .client import BinanceClient
from .exceptions import BinanceAPIError, NetworkError
from .logging_config import setup_logger

logger = setup_logger()


def _print_section(title: str, rows: list[tuple[str, str]]) -> None:
    """Print a titled block of key-value pairs to stdout."""
    width = 48
    print()
    print("┌" + "─" * width + "┐")
    print(f"│  {title:<{width - 2}}│")
    print("├" + "─" * width + "┤")
    for label, value in rows:
        line = f"  {label:<18}{value}"
        print(f"│{line:<{width}}│")
    print("└" + "─" * width + "┘")


def place_order_with_output(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> dict:
    """
    Place a Binance Futures order and display rich terminal output.

    Prints a pre-order "Request Summary" block, then either a detailed
    response table on success or an error message on failure.

    Args:
        client (BinanceClient): Initialised API client.
        symbol (str): Trading pair, e.g. "BTCUSDT".
        side (str): "BUY" or "SELL".
        order_type (str): "MARKET" or "LIMIT".
        quantity (float): Order quantity.
        price (float | None): Limit price, or None for MARKET orders.

    Returns:
        dict: Full response dict from the Binance API.

    Raises:
        BinanceAPIError: Re-raised after logging + printing error details.
        NetworkError: Re-raised after logging + printing error details.
    """
    price_display = f"{price:,.2f}" if price is not None else "Market price"

    # ── Pre-order summary ────────────────────────────────────────────────────
    summary_rows = [
        ("Symbol:", symbol),
        ("Side:", side),
        ("Type:", order_type),
        ("Quantity:", str(quantity)),
        ("Price:", price_display),
    ]
    _print_section("📋  Request Summary", summary_rows)

    logger.info(
        "Order request — symbol=%s side=%s type=%s qty=%s price=%s",
        symbol,
        side,
        order_type,
        quantity,
        price_display,
    )

    # ── Place the order ──────────────────────────────────────────────────────
    try:
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except (BinanceAPIError, NetworkError) as exc:
        msg = str(exc)
        print(f"\n❌  {msg}\n")
        logger.error("Order failed: %s", msg)
        raise

    # ── Success output ───────────────────────────────────────────────────────
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice") or response.get("price") or "N/A"

    logger.info(
        "Order placed successfully — orderId=%s status=%s executedQty=%s avgPrice=%s",
        order_id,
        status,
        executed_qty,
        avg_price,
    )

    # ── ASCII table (bonus) ──────────────────────────────────────────────────
    table_data = []
    field_map = [
        ("Order ID",       "orderId"),
        ("Client Order ID","clientOrderId"),
        ("Symbol",         "symbol"),
        ("Side",           "side"),
        ("Type",           "type"),
        ("Status",         "status"),
        ("Quantity",       "origQty"),
        ("Executed Qty",   "executedQty"),
        ("Avg Price",      "avgPrice"),
        ("Price",          "price"),
        ("Time in Force",  "timeInForce"),
        ("Reduce Only",    "reduceOnly"),
        ("Order Time",     "updateTime"),
    ]

    for label, key in field_map:
        value = response.get(key)
        if value is not None and value != "":
            table_data.append([label, value])

    print()
    print(tabulate(table_data, headers=["Field", "Value"], tablefmt="fancy_grid"))
    print("\n✅  Order placed successfully.\n")

    return response
