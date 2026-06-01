"""
Logging configuration for the Binance trading bot.

Sets up a named logger that outputs to both:
  - Console   (INFO level)
  - Rotating file logs/trading_bot.log  (DEBUG level, max 5 MB, 3 backups)
"""

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")
LOG_FORMAT = "[%(asctime)s] %(levelname)s %(name)s - %(message)s"
LOGGER_NAME = "trading_bot"


def setup_logger() -> logging.Logger:
    """
    Configure and return the 'trading_bot' logger.

    The logs/ directory is created automatically if it does not exist.

    Returns:
        logging.Logger: Fully configured logger instance.
    """
    # Ensure the logs directory exists.
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)

    # Prevent adding duplicate handlers if the function is called multiple times.
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)  # Capture everything; handlers filter further.

    formatter = logging.Formatter(LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    # ── Console Handler ─────────────────────────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # ── Rotating File Handler ────────────────────────────────────────────────
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    logger.debug("Logger initialised. Log file: %s", LOG_FILE)
    return logger
