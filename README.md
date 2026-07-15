# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application for placing MARKET, LIMIT, and
STOP_LIMIT orders on the Binance USDT-M Futures Testnet, with input
validation, structured logging, and clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance API client wrapper (all network calls live here)
    orders.py           # Order-building + placement logic (client/API layer)
    validators.py        # CLI input validation
    logging_config.py    # Logging setup (file + console)
  cli.py                 # CLI entry point (argparse)
  demo_mock_run.py       # Optional: exercises the full flow with a mocked API (no real keys needed)
  requirements.txt
  README.md
  logs/
    trading_bot.log      # Generated at runtime
```

**Design notes:**
- `cli.py` only parses/validates arguments and prints output — it never talks to Binance directly.
- `bot/client.py` is the only module that imports `python-binance` / makes network calls, and is the only place `TradingBotError` subclasses are raised for API/network issues.
- `bot/orders.py` translates a validated order into Binance API params and coordinates the request/response printing.
- Every outbound request and inbound response is logged to `logs/trading_bot.log`, along with any errors.

## Setup

### 1. Create a Binance Futures Testnet account
1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet handles auth).
3. Once logged in, go to **API Key** management on the testnet site and generate an API Key + Secret.
   > Testnet keys are separate from real Binance account keys and only work against the testnet.

### 2. Install dependencies
```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API credentials
```bash
export BINANCE_TESTNET_API_KEY="your_testnet_api_key"
export BINANCE_TESTNET_API_SECRET="your_testnet_api_secret"
```
(On Windows PowerShell: `$env:BINANCE_TESTNET_API_KEY="..."`)

Alternatively, pass them per-command with `--api-key` / `--api-secret`.

## Usage

### Market order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Stop-limit order (bonus order type)
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT \
  --quantity 0.01 --price 64000 --stop-price 64500
```

Each run prints:
1. An **order request summary** (symbol, side, type, quantity, price/stop price).
2. The **order response** (orderId, status, executedQty, avgPrice if available).
3. A final `[SUCCESS]` or `[FAILED]` message.

All requests, responses, and errors are also written to `logs/trading_bot.log`.

### Trying it without real API keys
`demo_mock_run.py` exercises the exact same validation → order-building →
logging → printing pipeline used by `cli.py`, but mocks the Binance network
call, so you can sanity-check the app's behavior without testnet credentials:
```bash
python demo_mock_run.py
```
This is a convenience script only — it is **not** part of the delivered
application and is not used when actually placing orders via `cli.py`.

## Error Handling

- **Invalid input** (bad symbol format, invalid side/type, non-numeric or
  non-positive quantity/price, missing price for LIMIT orders, etc.) is
  caught by `bot/validators.py` before any network call is made, and
  reported with a clear `[FAILED] Invalid input: ...` message.
- **API errors** (e.g. insufficient testnet balance, invalid symbol on
  Binance's side, bad precision) are caught around the
  `futures_create_order` call and re-raised as `APIRequestError`.
- **Network/connectivity errors** are caught separately and re-raised as
  `APIConnectionError`, so the failure reason is distinguishable in logs.
- All of the above are logged with full context (request params, or the
  exception message) before being surfaced to the user.

## Assumptions

- Only **USDT-margined perpetual futures** pairs are supported (symbols
  must end in `USDT`), matching the task's "USDT-M" scope.
- LIMIT and STOP_LIMIT orders use `timeInForce=GTC` (Good-Till-Cancelled)
  as a reasonable default, since the task did not specify a TIF policy.
- STOP_LIMIT is implemented as Binance's `STOP` order type (limit order
  triggered at a stop price) as the bonus third order type.
- The bot assumes a Binance Futures Testnet **hedge mode / one-way mode**
  account in its default configuration (no `positionSide` param is sent);
  if your testnet account uses hedge mode, add `positionSide` to
  `bot/orders.py` as needed.
- Quantity/price precision (lot size, tick size) is validated by Binance
  itself at request time; the app surfaces any resulting rejection as an
  `APIRequestError` rather than pre-validating exchange filters locally.

## Log Files

Sample log output (from `demo_mock_run.py`, covering one MARKET and one
LIMIT order) is included at `logs/trading_bot.log` in this repository.
Running `cli.py` against real testnet credentials will append real
request/response entries in the same format.
