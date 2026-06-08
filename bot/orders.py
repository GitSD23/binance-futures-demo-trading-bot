from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_input


class OrderService:
    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> tuple[dict[str, str], dict[str, Any]]:
        request_payload = validate_order_input(symbol, side, order_type, quantity, price)
        response = self.client.place_order(request_payload)
        return request_payload, response
