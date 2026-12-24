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


def _code_exists(rpcs: tuple[str, ...], address: str) -> bool:
    code = _read(rpcs, "eth_getCode", [address, "latest"])
    return bool(code and code != "0x")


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

    chain_id = int(_read(rpcs, "eth_chainId", []), 16)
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

    if pool_deployed:
        try:
            token0 = "0x" + _word(_call(rpcs, pool, "0x0dfe1681"))[-40:]
            token1 = "0x" + _word(_call(rpcs, pool, "0xd21220a7"))[-40:]
            result["pool_token0"] = token0
            result["pool_token1"] = token1
            result["pool_contains_hydra"] = (
                token0.lower() == token.lower() or token1.lower() == token.lower()
            )
            try:
                result["pool_fee_tier"] = _uint(_call(rpcs, pool, "0xddca3f43"))
                result["pool_liquidity_raw"] = str(
                    _uint(_call(rpcs, pool, "0x1a686502"))
                )
            except ChainReadError:
                result["pool_metadata_status"] = "PARTIAL"
        except ChainReadError as exc:
            result["pool_metadata_status"] = f"UNAVAILABLE: {exc}"
    else:
        result["pool_contains_hydra"] = False

    result["status"] = (
        "READS_OK"
        if token_deployed and pool_deployed and result.get("pool_contains_hydra") is True
        else "REVIEW_REQUIRED"
    )
    return result
