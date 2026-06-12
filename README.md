# Binance Futures Testnet Trading Bot

A command-line Python application for placing MARKET and LIMIT orders on the Binance USDT-M Futures Testnet using the `python-binance` library.

## Features

* Place MARKET and LIMIT BUY/SELL orders
* Binance Futures Testnet integration
* Command-line interface using `argparse`
* Input validation before API requests
* Environment-based API credential management
* Centralized logging of requests, responses, and errors
* Graceful exception handling
* Automatic Binance server time synchronization to prevent timestamp errors

---

## Project Structure

```text
.
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client setup and API interaction
│   ├── logging_config.py  # Shared logging configuration
│   ├── orders.py          # Order response parsing
│   └── validators.py      # Input validation
├── cli.py                 # Command-line entry point
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── logs/
    └── .gitkeep
```

---

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd Binance-futures-trading-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### Activate it

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If `pip` is unavailable on Windows:

```bash
py -m pip install -r requirements.txt
```

---

### 4. Configure environment variables

Create a `.env` file from `.env.example`.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux**

```bash
cp .env.example .env
```

Update the file:

```text
API_KEY=your_testnet_api_key
API_SECRET=your_testnet_secret
```

Generate your API credentials from the Binance Futures Testnet/Demo environment before running the application.

---

## Usage

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 200000
```

### Skip the confirmation prompt

```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --yes
```

---

## CLI Arguments

| Argument     | Required   | Description                      |
| ------------ | ---------- | -------------------------------- |
| `--symbol`   | Yes        | Trading pair (e.g. `BTCUSDT`)    |
| `--side`     | Yes        | `BUY` or `SELL`                  |
| `--type`     | Yes        | `MARKET` or `LIMIT`              |
| `--quantity` | Yes        | Order quantity greater than zero |
| `--price`    | LIMIT only | Limit price                      |
| `--yes`      | No         | Skip confirmation prompt         |

---

## Logging

Application logs are written to:

```text
logs/trading_bot.log
```

The log includes:

* Client initialization
* Server time synchronization
* API requests
* API responses
* Validation failures
* Network/API errors

This helps with debugging and provides an execution history.

---

## Testing

The application was tested on the Binance Futures Testnet by placing:

* MARKET BUY order
* LIMIT SELL order

Generated logs capture the corresponding API requests and responses.

---

## Assumptions

* The application targets Binance USDT-M Futures Testnet only.
* API credentials are loaded from a local `.env` file.
* MARKET and LIMIT orders are supported.
* LIMIT orders use `timeInForce=GTC`.
* Binance enforces symbol precision and quantity rules.
* One order is placed per CLI execution.

---

## Error Handling

The application handles:

* Invalid command-line input
* Validation errors
* Binance API exceptions
* Network-related failures
* Server time synchronization
* Unexpected runtime exceptions

All failures are logged with relevant details to simplify troubleshooting.

---

## Notes

* Runtime logs are generated automatically.
* The repository includes `.env.example` but does **not** include the actual `.env` file containing API credentials.
* Ensure your API keys have access to the Binance Futures Testnet/Demo environment before testing.
* The project is structured to separate CLI, validation, logging, and API interaction for better maintainability and readability.
