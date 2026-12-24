"""Read-only Binance spot market data adapter. No order endpoints are used."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

BASE_URL = "https://api.binance.com"
_ALLOWED_PATHS = frozenset({"/api/v3/ticker/24hr", "/api/v3/klines"})
STABLE_BASES = {"USDC", "USDT", "BUSD", "FDUSD", "TUSD", "USDE", "DAI", "USDS", "USDP"}
LEVERAGED_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")


class MarketDataError(RuntimeError):
    """Raised when a live market-data source is unavailable or malformed."""


def _get_json(path: str, params: dict[str, Any] | None = None) -> Any:
    try:
        base = urllib.parse.urlsplit(BASE_URL)
        _ = base.port
    except ValueError as exc:
        raise MarketDataError("Binance market-data base URL is malformed.") from exc
    if (
        base.scheme.lower() != "https"
        or base.hostname != "api.binance.com"
        or base.username is not None
        or base.password is not None
        or base.path not in ("", "/")
        or base.query
        or base.fragment
    ):
        raise MarketDataError("Market data is restricted to the Binance HTTPS API host.")
    if path not in _ALLOWED_PATHS:
        raise MarketDataError("Unsupported Binance market-data endpoint.")
    query = urllib.parse.urlencode(params or {})
    url = urllib.parse.urlunsplit(("https", "api.binance.com", path, query, ""))
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "HYDRA-Sentinel/0.2", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            payload = response.read()
        return json.loads(payload.decode("utf-8"))
    except Exception as exc:
        raise MarketDataError(f"Binance market-data request failed: {exc}") from exc


def _eligible_symbol(symbol: str) -> bool:
    if not symbol.endswith("USDT"):
        return False
    base = symbol[:-4]
    if not base or base in STABLE_BASES:
        return False
    if any(base.endswith(suffix) for suffix in LEVERAGED_SUFFIXES):
        return False
    return bool(re.fullmatch(r"[A-Z0-9]+", base))


def get_liquid_usdt_symbols(limit: int = 35) -> list[str]:
    """Select actively traded USDT spot pairs by actual 24h quote volume."""
    tickers = _get_json("/api/v3/ticker/24hr")
    eligible = [
        item for item in tickers
        if _eligible_symbol(str(item.get("symbol", "")))
        and float(item.get("quoteVolume", 0) or 0) >= 1_000_000
        and int(item.get("count", 0) or 0) > 0
    ]
    eligible.sort(key=lambda item: float(item.get("quoteVolume", 0) or 0), reverse=True)
    return [str(item["symbol"]) for item in eligible[: max(10, min(limit, 60))]]


def get_5m_features(symbol: str) -> dict[str, Any]:
    """Summarize the last 24 five-minute candles (two hours of observed data)."""
    rows = _get_json("/api/v3/klines", {"symbol": symbol, "interval": "5m", "limit": 24})
    if not isinstance(rows, list) or len(rows) < 20:
        raise MarketDataError(f"Insufficient five-minute candles for {symbol}.")
    first, last = rows[0], rows[-1]
    recent = rows[-6:]
    start_price = float(first[1])
    current_price = float(last[4])
    if start_price <= 0 or current_price <= 0:
        raise MarketDataError(f"Invalid price data for {symbol}.")
    quote_volume_2h = sum(float(row[7]) for row in rows)
    quote_volume_30m = sum(float(row[7]) for row in recent)
    taker_buy_quote_30m = sum(float(row[10]) for row in recent)
    returns = []
    closes = [float(row[4]) for row in rows]
    for previous, current in zip(closes, closes[1:], strict=False):
        if previous > 0:
            returns.append((current / previous - 1.0) * 100.0)
    mean_return = sum(returns) / len(returns)
    variance = sum((value - mean_return) ** 2 for value in returns) / max(1, len(returns) - 1)
    volatility_2h = variance ** 0.5 * (24 ** 0.5)
    recent_start = float(recent[0][1])
    change_30m = (current_price / recent_start - 1.0) * 100.0
    return {
        "symbol": symbol,
        "price": current_price,
        "change_2h": (current_price / start_price - 1.0) * 100.0,
        "change_30m": change_30m,
        "quote_volume_2h": quote_volume_2h,
        "taker_buy_ratio_30m": (
            taker_buy_quote_30m / quote_volume_30m if quote_volume_30m else 0.5
        ),
        "trades_2h": sum(int(row[8]) for row in rows),
        "volatility_2h": volatility_2h,
        "high_2h": max(float(row[2]) for row in rows),
        "low_2h": min(float(row[3]) for row in rows),
    }


def get_market_universe(limit: int = 35, workers: int = 5) -> list[dict[str, Any]]:
    """Fetch liquid symbols concurrently; unavailable pairs are omitted, never fabricated."""
    symbols = get_liquid_usdt_symbols(limit)
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max(1, min(workers, 8))) as pool:
        futures = {pool.submit(get_5m_features, symbol): symbol for symbol in symbols}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except MarketDataError:
                continue
    return results
