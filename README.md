# 🤖 Binance Futures Testnet Trading Bot

A command-line trading bot for **Binance USDT-M Futures Testnet** built with
pure Python (no third-party Binance libraries). Orders are signed with
**HMAC-SHA256** and submitted via direct REST calls.

> [!IMPORTANT]
> **You must supply your own Binance Futures Testnet API key and secret.**
> This project does not include any credentials. The bot will not run until
> you create a `.env` file with your own keys (see [Installation](#installation)).
> 
> ⚠️ **India users:** The Binance Futures Testnet (`testnet.binancefuture.com`)
> is geo-blocked or intermittently inaccessible from Indian IPs. You will need
> a VPN set to a non-Indian server (US, EU, or Singapore) to access the testnet
> website and generate API keys. The bot code itself is fully functional — it
> only requires valid credentials to connect.

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.9 or later |
| pip | Any modern version |

You will also need a **Binance Futures Testnet** account with API credentials:
👉 [https://testnet.binancefuture.com](https://testnet.binancefuture.com)

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-username/python-trading-bot.git
cd python-trading-bot

# 2. (Optional but recommended) Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API credentials
cp .env.example .env
# Open .env and fill in YOUR OWN testnet keys (see note below)
```

### Getting your API keys

1. Go to 👉 [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
   *(Use a VPN if the site is inaccessible from your region)*
2. Sign in with GitHub or Google
3. Click **"Generate Key"**
4. Copy the **API Key** and **Secret Key** shown on screen

Then open your `.env` file and paste them in:

```
BINANCE_API_KEY=paste_your_actual_api_key_here
BINANCE_API_SECRET=paste_your_actual_secret_key_here
```

> [!CAUTION]
> **Never share or commit your `.env` file.** Your secret key is shown only
> once on the testnet website — save it immediately. If you lose it, generate
> a new key pair.

> **Never commit your `.env` file to version control.**
> It is intentionally excluded via `.gitignore`.

---

## Project Structure

```
python-trading-bot/
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # Binance REST API wrapper (HMAC signing)
│   ├── exceptions.py        # BinanceAPIError, NetworkError
│   ├── logging_config.py    # Console + rotating file logger
│   ├── orders.py            # Order placement with rich CLI output
│   └── validators.py        # argparse-compatible input validators
├── cli.py                   # CLI entry point (argparse)
├── .env.example             # Environment variable template
├── requirements.txt         # Python dependencies
├── README.md
└── logs/                    # Auto-created at runtime
    └── trading_bot.log
```

---

## How to Run

### Market BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
```

### All available flags

| Flag | Required | Description |
|---|---|---|
| `--symbol` | ✅ Yes | Trading pair, e.g. `BTCUSDT`, `ETHUSDT` |
| `--side` | ✅ Yes | `BUY` or `SELL` (case-insensitive) |
| `--type` | ✅ Yes | `MARKET` or `LIMIT` (case-insensitive) |
| `--quantity` | ✅ Yes | Positive float, e.g. `0.01` |
| `--price` | LIMIT only | Required for `LIMIT`, forbidden for `MARKET` |

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Order placed successfully |
| `1` | Any error (API error, network error, bad input, etc.) |

---

## Sample Terminal Output

### Successful MARKET BUY

```
┌────────────────────────────────────────────────┐
│  📋  Request Summary                           │
├────────────────────────────────────────────────┤
│  Symbol:          BTCUSDT                      │
│  Side:            BUY                          │
│  Type:            MARKET                       │
│  Quantity:        0.01                         │
│  Price:           Market price                 │
└────────────────────────────────────────────────┘

╒═══════════════════╤════════════════════════════╕
│ Field             │ Value                      │
╞═══════════════════╪════════════════════════════╡
│ Order ID          │ 3799788540                 │
├───────────────────┼────────────────────────────┤
│ Client Order ID   │ x-Cb7ytekJ20250601123045   │
├───────────────────┼────────────────────────────┤
│ Symbol            │ BTCUSDT                    │
├───────────────────┼────────────────────────────┤
│ Side              │ BUY                        │
├───────────────────┼────────────────────────────┤
│ Type              │ MARKET                     │
├───────────────────┼────────────────────────────┤
│ Status            │ FILLED                     │
├───────────────────┼────────────────────────────┤
│ Quantity          │ 0.01                       │
├───────────────────┼────────────────────────────┤
│ Executed Qty      │ 0.01                       │
├───────────────────┼────────────────────────────┤
│ Avg Price         │ 67432.10                   │
╘═══════════════════╧════════════════════════════╛

✅  Order placed successfully.
```

### Successful LIMIT SELL

```
┌────────────────────────────────────────────────┐
│  📋  Request Summary                           │
├────────────────────────────────────────────────┤
│  Symbol:          BTCUSDT                      │
│  Side:            SELL                         │
│  Type:            LIMIT                        │
│  Quantity:        0.01                         │
│  Price:           95,000.00                    │
└────────────────────────────────────────────────┘

╒═══════════════════╤════════════════════════════╕
│ Field             │ Value                      │
╞═══════════════════╪════════════════════════════╡
│ Order ID          │ 3799802177                 │
├───────────────────┼────────────────────────────┤
│ Symbol            │ BTCUSDT                    │
├───────────────────┼────────────────────────────┤
│ Side              │ SELL                       │
├───────────────────┼────────────────────────────┤
│ Type              │ LIMIT                      │
├───────────────────┼────────────────────────────┤
│ Status            │ NEW                        │
├───────────────────┼────────────────────────────┤
│ Quantity          │ 0.01                       │
├───────────────────┼────────────────────────────┤
│ Executed Qty      │ 0                          │
├───────────────────┼────────────────────────────┤
│ Avg Price         │ 0                          │
├───────────────────┼────────────────────────────┤
│ Price             │ 95000                      │
├───────────────────┼────────────────────────────┤
│ Time in Force     │ GTC                        │
╘═══════════════════╧════════════════════════════╛

✅  Order placed successfully.
```

### Validation error

```
usage: trading_bot [-h] --symbol SYMBOL --side SIDE --type TYPE --quantity QTY [--price PRICE]
trading_bot: error: argument --side: Invalid side 'HOLD': must be 'BUY' or 'SELL' (case-insensitive).
```

### API / network error

```
❌  Binance API error 400: {'code': -1121, 'msg': 'Invalid symbol.'}
```

---

## Logging

Logs are written to **two destinations** simultaneously:

| Destination | Level | Location |
|---|---|---|
| Console (stdout) | INFO | Terminal |
| Rotating file | DEBUG | `logs/trading_bot.log` |

The `logs/` directory is created automatically on first run.
The log file rotates at **5 MB** and keeps **3 backups**
(`trading_bot.log.1`, `.2`, `.3`).

---

## Assumptions

1. **Testnet only** — The base URL is hardcoded to `https://testnet.binancefuture.com`.
   To target mainnet, set a different base URL in `BinanceClient.__init__`.

2. **USDT-M Futures** — All endpoints use the `/fapi/v1/` prefix. COIN-M or Spot
   APIs are not supported.

3. **LIMIT orders default to GTC** — `timeInForce` is set to `"GTC"` unless
   overridden programmatically via the `time_in_force` parameter of `client.place_order()`.

4. **One order per invocation** — The CLI places a single order and exits.
   Batch ordering or strategy execution would require extending `cli.py`.

5. **No position/balance validation** — The bot does not pre-check account
   balance or open positions before submitting. Validation is delegated to the
   Binance API, which returns a clear error on failure.

6. **Python 3.10+ type hints** — The `float | None` union syntax requires
   Python ≥ 3.10. For 3.9 compatibility, replace with `Optional[float]` from
   the `typing` module.

---

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP REST calls to the Binance API |
| `python-dotenv` | Load API credentials from `.env` |
| `tabulate` | Render the ASCII order-response table |

---

## License

MIT — use freely at your own risk. This is a testnet bot; never use it on
mainnet without thorough testing and risk management.
