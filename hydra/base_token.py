"""Read-only inspection of the existing HYDRA token and reported Base pool.

This module never signs, simulates, or broadcasts transactions. RPC responses are
observations, not proof of source verification, ownership, liquidity safety, or audit.
"""
from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

BASE_CHAIN_ID = 8453
DEFAULT_HYDRA_TOKEN = "0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91"
DEFAULT_HYDRA_POOL = "0xa4785b0053f9967f78745d359f12df6915fffe33"
DEFAULT_RPCS = ("https://mainnet.base.org", "https://base-rpc.publicnode.com")
_ADDRESS_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")
_ALLOWED_RPC_HOSTS = frozenset({"mainnet.base.org", "base-rpc.publicnode.com"})


class ChainReadError(RuntimeError):
    """Raised when a read-only Base inspection cannot be completed."""


def _address(value: str, label: str) -> str:
    value = value.strip()
    if not _ADDRESS_RE.fullmatch(value):
        raise ChainReadError(f"{label} must be a 20-byte EVM address.")
    return value


def _rpc_url(value: str) -> str:
    try:
        parsed = urllib.parse.urlsplit(value.strip())
        _ = parsed.port
    except ValueError as exc:
        raise ChainReadError("Base RPC URL is malformed.") from exc
    if (
        parsed.scheme.lower() != "https"
        or parsed.hostname not in _ALLOWED_RPC_HOSTS
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ChainReadError("RPC must use an approved HTTPS Base endpoint.")
    return value.strip()


def _rpc(url: str, method: str, params: list[Any]) -> Any:
    body = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    ).encode("utf-8")
    request = urllib.request.Request(
        _rpc_url(url),
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "HYDRA-Sentinel-ReadOnly/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise ChainReadError(f"Base RPC read failed: {exc}") from exc
    if not isinstance(payload, dict):
        raise ChainReadError("Base RPC returned a malformed JSON response.")
    if payload.get("error"):
        raise ChainReadError(f"Base RPC returned an error: {payload['error']}")
    return payload.get("result")


def _read(rpcs: tuple[str, ...], method: str, params: list[Any]) -> Any:
    errors: list[str] = []
    for endpoint in rpcs:
        try:
            return _rpc(endpoint, method, params)
        except Exception as exc:
            errors.append(str(exc))
    raise ChainReadError("; ".join(errors) or "No approved Base RPC endpoint configured.")


def _word(data: str, index: int = 0) -> str:
    raw = data.removeprefix("0x")
    start = index * 64
    if len(raw) < start + 64:
        raise ChainReadError("Contract returned malformed ABI data.")
    return raw[start:start + 64]


def _uint(data: str, index: int = 0) -> int:
    return int(_word(data, index), 16)


def _abi_string(data: str) -> str:
    raw = bytes.fromhex(data.removeprefix("0x"))
    if len(raw) == 32:
        return raw.rstrip(b"\x00").decode("utf-8", errors="replace")
    if len(raw) < 64:
        return ""
    offset = int.from_bytes(raw[:32], "big")
    if offset + 32 > len(raw):
        return ""
    length = int.from_bytes(raw[offset:offset + 32], "big")
    end = offset + 32 + length
    if end > len(raw):
        return ""
    return raw[offset + 32:end].decode("utf-8", errors="replace")


def _call(rpcs: tuple[str, ...], target: str, selector: str) -> str:
    return _read(rpcs, "eth_call", [{"to": target, "data": selector}, "latest"])


def _call_data(rpcs: tuple[str, ...], target: str, calldata: str) -> str:
    return _read(rpcs, "eth_call", [{"to": target, "data": calldata}, "latest"])


def _address_word(data: str, index: int = 0) -> str:
    return "0x" + _word(data, index)[-40:]


def _bool(data: str, index: int = 0) -> bool:
    return _uint(data, index) != 0


def _signed_word(data: str, bits: int = 24, index: int = 0) -> int:
    value = _uint(data, index) & ((1 << bits) - 1)
    sign_bit = 1 << (bits - 1)
    return value - (1 << bits) if value & sign_bit else value


def _balance_of(rpcs: tuple[str, ...], token: str, account: str) -> int:
    calldata = "0x70a08231" + account.lower().removeprefix("0x").rjust(64, "0")
    return _uint(_call_data(rpcs, token, calldata))


def _decode_string_call(rpcs: tuple[str, ...], target: str, selector: str) -> str:
    return _abi_string(_call(rpcs, target, selector))


def _code_exists(rpcs: tuple[str, ...], address: str) -> bool:
    code = _read(rpcs, "eth_getCode", [address, "latest"])
    return bool(code and code != "0x")


def _storage_word(rpcs: tuple[str, ...], address: str, slot: str) -> str:
    value = _read(rpcs, "eth_getStorageAt", [address, slot, "latest"])
    if not isinstance(value, str) or not value.startswith("0x") or len(value) != 66:
        raise ChainReadError("Base RPC returned malformed contract storage data.")
    return value


def inspect_dexscreener_pair(
    pool_address: str,
    token_address: str,
) -> dict[str, Any]:
    """Fetch public DEX Screener data for one exact Base pool; never submits transactions."""
    pool = _address(pool_address, "pool address")
    token = _address(token_address, "HYDRA token address")
    url = f"https://api.dexscreener.com/latest/dex/pairs/base/{pool}"
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "HYDRA-Sentinel-ReadOnly/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise ChainReadError(f"DEX Screener market data unavailable: {exc}") from exc
    pairs = payload.get("pairs") if isinstance(payload, dict) else None
    if not isinstance(pairs, list):
        raise ChainReadError("DEX Screener returned an unexpected pair response.")
    pair = next(
        (
            item for item in pairs
            if isinstance(item, dict)
            and str(item.get("chainId", "")).lower() == "base"
            and str(item.get("pairAddress", "")).lower() == pool.lower()
        ),
        None,
    )
    if pair is None:
        raise ChainReadError("The exact reported pool was not returned for Base.")
    base = pair.get("baseToken") if isinstance(pair.get("baseToken"), dict) else {}
    quote = pair.get("quoteToken") if isinstance(pair.get("quoteToken"), dict) else {}
    base_address = str(base.get("address", ""))
    quote_address = str(quote.get("address", ""))
    token_is_base = base_address.lower() == token.lower()
    token_is_quote = quote_address.lower() == token.lower()
    if not token_is_base and not token_is_quote:
        raise ChainReadError("Reported DEX pair does not contain the configured HYDRA token.")
    liquidity = pair.get("liquidity") if isinstance(pair.get("liquidity"), dict) else {}
    volume = pair.get("volume") if isinstance(pair.get("volume"), dict) else {}
    txns = pair.get("txns") if isinstance(pair.get("txns"), dict) else {}
    day = txns.get("h24") if isinstance(txns.get("h24"), dict) else {}
    return {
        "source": "DEX Screener public API",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "chain_id": 8453,
        "dex_id": str(pair.get("dexId", "Unavailable")),
        "pair_address": pool,
        "base_symbol": str(base.get("symbol", "Unknown")),
        "base_address": base_address,
        "quote_symbol": str(quote.get("symbol", "Unknown")),
        "quote_address": quote_address,
        "hydra_is_base": token_is_base,
        "hydra_is_quote": token_is_quote,
        "base_reserve": liquidity.get("base"),
        "quote_reserve": liquidity.get("quote"),
        "liquidity_usd_reported": liquidity.get("usd"),
        "volume_24h_usd_reported": volume.get("h24"),
        "buys_24h_reported": day.get("buys"),
        "sells_24h_reported": day.get("sells"),
        "price_usd_reported": pair.get("priceUsd"),
        "pair_url": pair.get("url"),
    }


def inspect_hydra(
    token_address: str | None = None,
    pool_address: str | None = None,
) -> dict[str, Any]:
    """Read Base chain identity, HYDRA ERC-20 metadata, and reported pool metadata."""
    token = _address(
        token_address or os.getenv("HYDRA_TOKEN_ADDRESS", DEFAULT_HYDRA_TOKEN),
        "HYDRA token address",
    )
    pool = _address(
        pool_address or os.getenv("HYDRA_POOL_ADDRESS", DEFAULT_HYDRA_POOL),
        "HYDRA pool address",
    )
    configured = tuple(
        item.strip()
        for item in os.getenv("HYDRA_BASE_RPC_URLS", "").split(",")
        if item.strip()
    )
    rpcs = configured or DEFAULT_RPCS

    chain_hex = _read(rpcs, "eth_chainId", [])
    try:
        chain_id = int(chain_hex, 16)
    except (TypeError, ValueError) as exc:
        raise ChainReadError("Base RPC did not return a valid chain ID.") from exc
    if chain_id != BASE_CHAIN_ID:
        raise ChainReadError(f"RPC chain ID is {chain_id}, expected Base {BASE_CHAIN_ID}.")

    token_deployed = _code_exists(rpcs, token)
    pool_deployed = _code_exists(rpcs, pool)
    result: dict[str, Any] = {
        "chain_id": chain_id,
        "token_address": token,
        "pool_address": pool,
        "token_deployed": token_deployed,
        "pool_deployed": pool_deployed,
        "source_verification": "NOT_CHECKED",
        "explorer_url": f"https://basescan.org/address/{token}#code",
        "pool_explorer_url": f"https://basescan.org/address/{pool}",
        "read_only": True,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    if not token_deployed:
        result["status"] = "TOKEN_NOT_DEPLOYED"
        return result

    # EIP-1967 checks are indicators only; nonstandard proxy patterns may differ.
    implementation_slot = (
        "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
    )
    beacon_slot = (
        "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"
    )
    try:
        implementation_word = _storage_word(rpcs, token, implementation_slot)
        beacon_word = _storage_word(rpcs, token, beacon_slot)
        result["eip1967_implementation"] = _address_word(implementation_word)
        result["eip1967_beacon"] = _address_word(beacon_word)
        result["eip1967_proxy_detected"] = (
            int(result["eip1967_implementation"], 16) != 0
            or int(result["eip1967_beacon"], 16) != 0
        )
    except ChainReadError as exc:
        result["proxy_slot_status"] = f"UNAVAILABLE: {exc}"

    name = _abi_string(_call(rpcs, token, "0x06fdde03"))
    symbol = _abi_string(_call(rpcs, token, "0x95d89b41"))
    decimals = _uint(_call(rpcs, token, "0x313ce567"))
    supply_raw = _uint(_call(rpcs, token, "0x18160ddd"))
    if decimals > 36:
        raise ChainReadError("Token decimals exceed the supported display range.")

    result.update({
        "name": name,
        "symbol": symbol,
        "decimals": decimals,
        "total_supply_raw": str(supply_raw),
        "total_supply": str(Decimal(supply_raw) / (Decimal(10) ** decimals)),
    })

    # Read the exact getters in the recovered project-supplied HydraToken source.
    # These values are chain observations; they do not prove source/bytecode equivalence.
    source_getters = {
        "admin": "0xf851a440",
        "original_admin": "0x1c7b2ff4",
        "is_verified_flag": "0x80007e83",
        "metadata_locked": "0xd7e45cd7",
        "max_supply_raw": "0x32cb6b0c",
        "image_url": "0xaba83150",
        "metadata_uri": "0x392f37e9",
        "context": "0xd0496d6a",
    }
    try:
        result["admin"] = _address_word(_call(rpcs, token, source_getters["admin"]))
        result["original_admin"] = _address_word(
            _call(rpcs, token, source_getters["original_admin"])
        )
        result["is_verified_flag"] = _bool(
            _call(rpcs, token, source_getters["is_verified_flag"])
        )
        result["metadata_locked"] = _bool(
            _call(rpcs, token, source_getters["metadata_locked"])
        )
        max_supply_raw = _uint(_call(rpcs, token, source_getters["max_supply_raw"]))
        result["max_supply_raw"] = str(max_supply_raw)
        result["max_supply"] = str(Decimal(max_supply_raw) / (Decimal(10) ** decimals))
        result["image_url"] = _decode_string_call(rpcs, token, source_getters["image_url"])
        result["metadata_uri"] = _decode_string_call(
            rpcs, token, source_getters["metadata_uri"]
        )
        result["context"] = _decode_string_call(rpcs, token, source_getters["context"])
        result["original_admin_balance_raw"] = str(
            _balance_of(rpcs, token, result["original_admin"])
        )
        result["current_admin_balance_raw"] = str(
            _balance_of(rpcs, token, result["admin"])
        )
    except ChainReadError as exc:
        result["source_getters_status"] = f"UNAVAILABLE: {exc}"

    if pool_deployed:
        try:
            token0 = "0x" + _word(_call(rpcs, pool, "0x0dfe1681"))[-40:]
            token1 = "0x" + _word(_call(rpcs, pool, "0xd21220a7"))[-40:]
            result["pool_token0"] = token0
            result["pool_token1"] = token1
            result["pool_contains_hydra"] = (
                token0.lower() == token.lower() or token1.lower() == token.lower()
            )
            result["pool_token0_balance_raw"] = str(_balance_of(rpcs, token0, pool))
            result["pool_token1_balance_raw"] = str(_balance_of(rpcs, token1, pool))
            if token0.lower() == token.lower():
                result["pool_hydra_balance_raw"] = result["pool_token0_balance_raw"]
                result["pool_quote_token"] = token1
                result["pool_quote_balance_raw"] = result["pool_token1_balance_raw"]
            elif token1.lower() == token.lower():
                result["pool_hydra_balance_raw"] = result["pool_token1_balance_raw"]
                result["pool_quote_token"] = token0
                result["pool_quote_balance_raw"] = result["pool_token0_balance_raw"]
            try:
                result["pool_fee_tier"] = _uint(_call(rpcs, pool, "0xddca3f43"))
                result["pool_liquidity_raw"] = str(
                    _uint(_call(rpcs, pool, "0x1a686502"))
                )
                slot0 = _call(rpcs, pool, "0x3850c7bd")
                result["pool_sqrt_price_x96"] = str(_uint(slot0, 0))
                result["pool_current_tick"] = _signed_word(slot0, 24, 1)
                result["pool_observation_index"] = _uint(slot0, 2)
                result["pool_observation_cardinality"] = _uint(slot0, 3)
                result["pool_observation_cardinality_next"] = _uint(slot0, 4)
                result["pool_fee_protocol"] = _uint(slot0, 5)
                result["pool_unlocked"] = _bool(slot0, 6)
            except ChainReadError:
                result["pool_metadata_status"] = "PARTIAL"
        except ChainReadError as exc:
            result["pool_metadata_status"] = f"UNAVAILABLE: {exc}"
    else:
        result["pool_contains_hydra"] = False

    try:
        result["market_data"] = inspect_dexscreener_pair(pool, token)
    except ChainReadError as exc:
        result["market_data_status"] = f"UNAVAILABLE: {exc}"

    result["status"] = (
        "READS_OK"
        if token_deployed and pool_deployed and result.get("pool_contains_hydra") is True
        else "REVIEW_REQUIRED"
    )
    return result
