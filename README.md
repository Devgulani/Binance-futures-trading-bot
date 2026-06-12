# Binance Futures Testnet Trading Bot

A command-line Python bot for placing MARKET and LIMIT orders on the Binance USDT-M Futures Testnet.

## Features

- Binance Futures Testnet client configuration
- MARKET and LIMIT BUY/SELL orders
- Input validation before any network request
- Optional confirmation prompt before order placement
- Centralized order execution logic
- File logging to `logs/trading_bot.log`
- Environment-based API credentials via `.env`

## Project Structure

```text
.
|-- bot/
|   |-- __init__.py
|   |-- client.py          # Binance client setup and order placement helpers
|   |-- logging_config.py  # Shared logger configuration
|   |-- orders.py          # Order response parsing
|   `-- validators.py      # CLI input validation
|-- cli.py                 # Command-line entry point
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
`-- logs/
    `-- .gitkeep
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create your environment file.

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

4. Add your Binance Futures Testnet credentials to `.env`.

```text
API_KEY=your_testnet_api_key_here
API_SECRET=your_testnet_api_secret_here
```

You can create testnet credentials at [https://testnet.binancefuture.com](https://testnet.binancefuture.com).

## Usage

Place a market order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a limit order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

Skip the confirmation prompt:

```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --yes
```

## CLI Arguments

| Argument | Required | Description |
| --- | --- | --- |
| `--symbol` | Yes | Trading pair in uppercase, for example `BTCUSDT` |
| `--side` | Yes | `BUY` or `SELL` |
| `--type` | Yes | `MARKET` or `LIMIT` |
| `--quantity` | Yes | Order quantity greater than zero |
| `--price` | LIMIT only | Limit price greater than zero |
| `--yes` | No | Skip the confirmation prompt |

## Notes

- This project supports USDT-M Futures Testnet orders only.
- LIMIT orders use `timeInForce=GTC`.
- The bot places one order per CLI invocation.
- Binance still enforces symbol, quantity, and precision rules on testnet.
- Runtime logs are generated automatically and are not committed.
