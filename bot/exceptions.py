"""
Custom exceptions for the Binance trading bot.
"""


class BinanceAPIError(Exception):
    """
    Raised when the Binance API returns a non-2xx HTTP response.

    Attributes:
        message (str): Human-readable error description.
        response (dict | None): Parsed JSON body from the API response, if available.
    """

    def __init__(self, message: str, response: dict = None):
        super().__init__(message)
        self.message = message
        self.response = response

    def __str__(self):
        if self.response:
            return f"{self.message} | API Response: {self.response}"
        return self.message


class NetworkError(Exception):
    """
    Raised when a network-level error occurs (e.g., connection timeout,
    DNS failure, or any requests.exceptions.RequestException).

    Attributes:
        message (str): Human-readable error description.
    """

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return self.message
