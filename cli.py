from __future__ import annotations

import argparse
import logging
import os
import sys
from typing import Any

from bot.client import BinanceAPIError, BinanceFuturesClient, BinanceNetworkError
from bot.logging_config import configure_logging
from bot.orders import OrderService
from bot.validators import ValidationError, validate_order_input


LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, for example 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders, for example 65000")
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://demo-fapi.binance.com"),
        help="Binance Futures API base URL",
    )
    parser.add_argument(
        "--log-file",
        default=os.getenv("TRADING_BOT_LOG_FILE", "logs/trading_bot.log"),
        help="Path to the log file",
    )
    return parser


def print_order_summary(payload: dict[str, str]) -> None:
    print("\nOrder request summary")
    print("---------------------")
    for key in ("symbol", "side", "type", "quantity", "price", "timeInForce"):
        if key in payload:
            print(f"{key}: {payload[key]}")


def print_order_response(response: dict[str, Any]) -> None:
    print("\nOrder response details")
    print("----------------------")
    fields = {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
        "clientOrderId": response.get("clientOrderId"),
    }
    for key, value in fields.items():
        if value is not None:
            print(f"{key}: {value}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(args.log_file)

    try:
        validated_payload = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            print(
                "Failure: set BINANCE_API_KEY and BINANCE_API_SECRET environment variables first.",
                file=sys.stderr,
            )
            return 1

        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
        )
        service = OrderService(client)
        request_payload, response = service.place_order(
            symbol=validated_payload["symbol"],
            side=validated_payload["side"],
            order_type=validated_payload["type"],
            quantity=validated_payload["quantity"],
            price=validated_payload.get("price"),
        )

        print_order_summary(request_payload)
        print_order_response(response)
        print("\nSuccess: order submitted to Binance Futures Testnet.")
        return 0
    except ValidationError as exc:
        LOGGER.error("Validation failed: %s", exc)
        print(f"Failure: invalid input - {exc}", file=sys.stderr)
        return 2
    except (BinanceAPIError, BinanceNetworkError) as exc:
        print(f"Failure: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        LOGGER.exception("Unexpected error")
        print(f"Failure: unexpected error - {exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
