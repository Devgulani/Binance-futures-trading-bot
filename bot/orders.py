def parse_order_result(response: dict) -> dict:
    """
    Extract the display-relevant fields from a raw Binance order response.

    avgPrice is returned as "0" by Binance for a LIMIT order that has not
    filled yet, so replace it with a readable label.
    """
    avg_price = response.get("avgPrice") or response.get("price", "N/A")

    if avg_price in ("0", "0.00000", "0.00"):
        avg_price = "Pending (order not yet filled)"

    return {
        "order_id": response.get("orderId", "N/A"),
        "status": response.get("status", "N/A"),
        "executed_qty": response.get("executedQty", "0"),
        "avg_price": avg_price,
    }
