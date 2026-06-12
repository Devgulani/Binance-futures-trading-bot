import os
import time
from typing import Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger()

# Binance USDT-M Futures Testnet base URL.
# python-binance's testnet=True flag covers spot only; this override is required
# to route futures requests to the correct testnet endpoint.
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com/fapi"


def sync_server_time(client: Client) -> None:
    """
    Synchronize the client timestamp offset with Binance Futures server time.

    python-binance applies timestamp_offset when building signed request
    timestamps, which prevents -1021 errors caused by local clock drift.
    """
    try:
        server_time = client.futures_time()["serverTime"]
        local_time = int(time.time() * 1000)
        client.timestamp_offset = server_time - local_time
        logger.info(
            "Synchronized Binance server time offset: %sms",
            client.timestamp_offset,
        )
    except BinanceRequestException as e:
        logger.error(f"Network error during time synchronization: {e}")
        raise
    except BinanceAPIException as e:
        logger.error(
            f"API error during time synchronization: code={e.code} msg={e.message}"
        )
        raise
    except Exception as e:
        logger.error(f"Unexpected error during time synchronization: {e}")
        raise


def get_client() -> Client:
    """
    Build and return a Binance client configured for the Futures Testnet.

    Reads API_KEY and API_SECRET from the environment or a .env file.
    Raises EnvironmentError if either credential is missing.
    """
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        raise EnvironmentError(
            "API_KEY and API_SECRET must be set in your .env file. "
            "See .env.example for reference."
        )

    logger.info("Initialising Binance Futures Testnet client.")

    client = Client(api_key, api_secret, testnet=True)
    client.FUTURES_URL = FUTURES_TESTNET_URL
    sync_server_time(client)

    return client


def ping_testnet(client: Client) -> None:
    """
    Send a lightweight ping to verify connectivity and credentials.

    Call this once before placing any orders to surface auth/network
    problems early with a clear error message.
    """
    try:
        client.futures_ping()
        logger.info("Testnet connection verified.")
    except BinanceRequestException as e:
        logger.error(f"Network error during connection check: {e}")
        raise
    except BinanceAPIException as e:
        logger.error(f"API error during connection check: code={e.code} msg={e.message}")
        raise


def _place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Build the parameter dict and submit a futures order.

    This is the single place where futures_create_order() is called.
    """
    params: dict = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"

    logger.info(f"Placing order | {params}")

    try:
        response = client.futures_create_order(**params)
        logger.info(f"Order response | {response}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API error | code={e.code} | message={e.message}")
        raise
    except BinanceRequestException as e:
        logger.error(f"Network error while placing order | {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error while placing order | {e}")
        raise


def market_buy(client: Client, symbol: str, quantity: float) -> dict:
    """Place a MARKET BUY order. Fills immediately at the best available price."""
    return _place_order(client, symbol, "BUY", "MARKET", quantity)


def market_sell(client: Client, symbol: str, quantity: float) -> dict:
    """Place a MARKET SELL order. Fills immediately at the best available price."""
    return _place_order(client, symbol, "SELL", "MARKET", quantity)


def limit_buy(client: Client, symbol: str, quantity: float, price: float) -> dict:
    """Place a LIMIT BUY order. Rests on the order book until price is reached."""
    return _place_order(client, symbol, "BUY", "LIMIT", quantity, price)


def limit_sell(client: Client, symbol: str, quantity: float, price: float) -> dict:
    """Place a LIMIT SELL order. Rests on the order book until price is reached."""
    return _place_order(client, symbol, "SELL", "LIMIT", quantity, price)
