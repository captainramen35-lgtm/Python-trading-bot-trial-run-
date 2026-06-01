"""
Binance REST API client for Futures Testnet (USDT-M).

Handles:
  - HMAC-SHA256 request signing
  - Authenticated and public REST requests
  - Structured error propagation via BinanceAPIError / NetworkError
"""

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .exceptions import BinanceAPIError, NetworkError
from .logging_config import setup_logger

logger = setup_logger()

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    """
    Thin wrapper around the Binance Futures Testnet REST API.

    All signed requests use HMAC-SHA256 over the URL-encoded parameter string
    (including the `timestamp` field) as required by the Binance API spec.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = TESTNET_BASE_URL,
    ):
        """
        Initialise the client.

        Args:
            api_key (str): Binance Futures Testnet API key.
            api_secret (str): Binance Futures Testnet API secret.
            base_url (str): Base URL for the Binance Futures Testnet API.
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self.api_key})
        logger.debug(
            "BinanceClient initialised with base_url=%s", self.base_url
        )

    # ── Internal helpers ───────────────────────────────────────────────────

    @staticmethod
    def _get_timestamp() -> int:
        """Return current UTC time in milliseconds."""
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        """
        Compute the HMAC-SHA256 signature for a parameter dictionary.

        The signature is calculated over the URL-encoded representation of
        *params*, which must already include the `timestamp` key.

        Args:
            params (dict): Query / body parameters including `timestamp`.

        Returns:
            str: Hex-encoded HMAC-SHA256 signature.
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        logger.debug("Signing query string: %s", query_string)
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict = None,
        signed: bool = False,
    ) -> Any:
        """
        Execute an HTTP request against the Binance REST API.

        Args:
            method (str): HTTP verb — "GET" or "POST".
            endpoint (str): API path, e.g. "/fapi/v1/order".
            params (dict | None): Query / body parameters.
            signed (bool): Whether to append timestamp + signature.

        Returns:
            Any: Parsed JSON response body.

        Raises:
            BinanceAPIError: On any non-2xx HTTP response.
            NetworkError: On any network-level failure.
        """
        params = dict(params) if params else {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"

        logger.debug(
            "REQUEST  method=%s  url=%s  params=%s", method, url, params
        )

        try:
            if method.upper() == "GET":
                response = self._session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = self._session.post(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.exceptions.RequestException as exc:
            logger.error("Network error: %s", exc)
            raise NetworkError(f"Network error while calling {url}: {exc}") from exc

        logger.debug(
            "RESPONSE status=%s  body=%s",
            response.status_code,
            response.text[:2000],  # Truncate very long bodies in the log.
        )

        if not response.ok:
            try:
                error_data = response.json()
            except ValueError:
                error_data = None
            msg = (
                f"Binance API error {response.status_code}: "
                f"{error_data.get('msg', response.text) if error_data else response.text}"
            )
            logger.error(msg)
            raise BinanceAPIError(msg, response=error_data)

        return response.json()

    # ── Public API methods ────────────────────────────────────────────────

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        time_in_force: str = None,
    ) -> dict:
        """
        Place a new Futures order via POST /fapi/v1/order.

        Args:
            symbol (str): Trading pair, e.g. "BTCUSDT".
            side (str): "BUY" or "SELL".
            order_type (str): "MARKET" or "LIMIT".
            quantity (float): Order quantity in base asset units.
            price (float | None): Limit price; required for LIMIT orders.
            time_in_force (str | None): Time-in-force for LIMIT orders
                                        (defaults to "GTC").

        Returns:
            dict: Full order response from the Binance API.

        Raises:
            BinanceAPIError: If the API returns a non-2xx status.
            NetworkError: On network-level failure.
        """
        params: dict = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = time_in_force if time_in_force else "GTC"

        logger.info(
            "Placing %s %s order: symbol=%s qty=%s price=%s",
            side,
            order_type,
            symbol,
            quantity,
            price if price is not None else "MARKET",
        )

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
