from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


LOGGER = logging.getLogger(__name__)


class BinanceAPIError(RuntimeError):
    pass


class BinanceNetworkError(RuntimeError):
    pass


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://demo-fapi.binance.com",
        recv_window: int = 5000,
        timeout: int = 15,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret are required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout

    def place_order(self, order_payload: dict[str, str]) -> dict[str, Any]:
        payload = dict(order_payload)
        payload.setdefault("newOrderRespType", "RESULT")

        if payload["type"] == "LIMIT":
            payload.setdefault("timeInForce", "GTC")

        return self._signed_request("POST", "/fapi/v1/order", payload)

    def _signed_request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        request_params = dict(params or {})
        request_params["timestamp"] = int(time.time() * 1000)
        request_params["recvWindow"] = self.recv_window

        query = urlencode(request_params)
        signature = hmac.new(self.api_secret, query.encode("utf-8"), hashlib.sha256).hexdigest()
        signed_query = f"{query}&signature={signature}"
        url = f"{self.base_url}{path}?{signed_query}"

        LOGGER.info("API request %s %s params=%s", method, path, request_params)

        request = Request(url, method=method, headers={"X-MBX-APIKEY": self.api_key})

        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw_body = response.read().decode("utf-8")
                data = json.loads(raw_body) if raw_body else {}
                LOGGER.info("API response status=%s body=%s", response.status, data)
                return data
        except HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            LOGGER.error("API error status=%s body=%s", exc.code, body)
            raise BinanceAPIError(f"Binance API error {exc.code}: {body}") from exc
        except URLError as exc:
            LOGGER.error("Network error: %s", exc)
            raise BinanceNetworkError(f"Network error: {exc.reason}") from exc
        except TimeoutError as exc:
            LOGGER.error("Request timed out")
            raise BinanceNetworkError("Request timed out") from exc
