import argparse
import sys
from typing import Optional

from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import get_client, limit_buy, limit_sell, market_buy, market_sell, ping_testnet
from bot.logging_config import setup_logger
from bot.orders import parse_order_result
from bot.validators import ValidationError, validate_order_inputs

logger = setup_logger()

# Maps (side, order_type) to the correct client function.
# Adding a new order type only requires adding a row here.
ORDER_DISPATCH = {
    ("BUY", "MARKET"): market_buy,
    ("SELL", "MARKET"): market_sell,
    ("BUY", "LIMIT"): limit_buy,
    ("SELL", "LIMIT"): limit_sell,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity (must be > 0)",
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit price; required for LIMIT orders",
    )
    parser.add_argument("--yes", action="store_true", help="Skip confirmation prompt")
    return parser


def print_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> None:
    print("\n------------ ORDER SUMMARY ------------\n")
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    print("\n---------------------------------------\n")


def print_order_result(result: dict) -> None:
    print("Order placed successfully\n")
    print(f"  Order ID          : {result['order_id']}")
    print(f"  Status            : {result['status']}")
    print(f"  Executed Quantity : {result['executed_qty']}")
    print(f"  Average Price     : {result['avg_price']}")
    print()


def confirm_order() -> bool:
    """Prompt the user to confirm before sending the order."""
    try:
        answer = input("Proceed with this order? [y/N]: ").strip().lower()
        return answer == "y"
    except (KeyboardInterrupt, EOFError):
        print()
        return False


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        validated = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as e:
        print(f"\nValidation error: {e}\n")
        logger.warning(f"Input validation failed: {e}")
        sys.exit(1)

    print_order_summary(
        symbol=validated["symbol"],
        side=validated["side"],
        order_type=validated["order_type"],
        quantity=validated["quantity"],
        price=validated["price"],
    )

    if not args.yes and not confirm_order():
        print("\nOrder cancelled.\n")
        sys.exit(0)

    try:
        client = get_client()
        ping_testnet(client)

        order_fn = ORDER_DISPATCH[(validated["side"], validated["order_type"])]

        if validated["order_type"] == "LIMIT":
            response = order_fn(
                client,
                validated["symbol"],
                validated["quantity"],
                validated["price"],
            )
        else:
            response = order_fn(client, validated["symbol"], validated["quantity"])

        result = parse_order_result(response)
        print_order_result(result)

    except EnvironmentError as e:
        print(f"\nConfiguration error: {e}\n")
        sys.exit(1)
    except BinanceAPIException as e:
        print(f"\nBinance API error (code {e.code}): {e.message}\n")
        sys.exit(1)
    except BinanceRequestException as e:
        print(f"\nNetwork error: could not reach Binance Testnet.\n   Details: {e}\n")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"\nUnexpected error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
