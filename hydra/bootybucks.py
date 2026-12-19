"""Read-only Base-chain checks for the configured Booty Bucks token."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Any

CHAIN_ID = 8453
DEFAULT_TOKEN = "0x72fe72Bd95D98383bF13A48d3B4e6E9Cd260dE7a"
DEFAULT_RPCS = ("https://mainnet.base.org", "https://base-rpc.publicnode.com")


class ChainReadError(RuntimeError):
    """Raised when Base RPC reads cannot be completed."""


def _validate_rpc_url(url: str) -> str:
    """Require an HTTPS RPC URL before passing it to urllib."""
    try:
        parsed = urllib.parse.urlsplit(url.strip())
        _ = parsed.port  # Force malformed ports to fail validation.
    except ValueError as exc:
        raise ChainReadError("Base RPC URL is malformed.") from exc
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
    ):
        raise ChainReadError("Base RPC URL must be an HTTPS URL without credentials or fragment.")
    return url.strip()


def _rpc(url: str, method: str, params: list[Any]) -> Any:
    safe_url = _validate_rpc_url(url)
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request(
        safe_url, data=body, headers={"Content-Type": "application/json", "User-Agent": "HYDRA-Sentinel/0.2"}
    )
    with urllib.request.urlopen(request, timeout=12) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("error"):
        raise ChainReadError(str(payload["error"]))
    return payload.get("result")


def _read_any(rpcs: tuple[str, ...], method: str, params: list[Any]) -> Any:
    errors = []
    for url in rpcs:
        try:
            return _rpc(url, method, params)
        except Exception as exc:
            errors.append(str(exc))
    raise ChainReadError("; ".join(errors) or "No Base RPC endpoints configured.")


def _decode_uint(hex_value: str) -> int:
    return int(hex_value, 16)


def _decode_string(hex_value: str) -> str:
    raw = bytes.fromhex(hex_value.removeprefix("0x"))
    if len(raw) < 64:
        return ""
    offset = int.from_bytes(raw[:32], "big")
    if offset + 32 > len(raw):
        return ""
    length = int.from_bytes(raw[offset:offset + 32], "big")
    return raw[offset + 32:offset + 32 + length].decode("utf-8", errors="replace")


def inspect_bootybucks(address: str | None = None) -> dict[str, Any]:
    """Check chain, deployed bytecode and ERC-20 metadata; never signs or sends transactions."""
    token = (address or os.getenv("HYDRA_BOOTYBUCKS_ADDRESS") or DEFAULT_TOKEN).strip()
    if len(token) != 42 or not token.startswith("0x"):
        raise ChainReadError("Booty Bucks address must be a 20-byte EVM address.")
    rpcs = tuple(
        value.strip() for value in os.getenv("HYDRA_BASE_RPC_URLS", "").split(",") if value.strip()
    ) or DEFAULT_RPCS

    chain_hex = _read_any(rpcs, "eth_chainId", [])
    chain_id = int(chain_hex, 16)
    code = _read_any(rpcs, "eth_getCode", [token, "latest"])
    deployed = bool(code and code != "0x")
    result: dict[str, Any] = {
        "address": token,
        "chain_id": chain_id,
        "chain_match": chain_id == CHAIN_ID,
        "deployed": deployed,
        "source_verification": "Not confirmed by this RPC check",
        "explorer_url": f"https://basescan.org/token/{token}",
        "read_only": True,
    }
    if not deployed or chain_id != CHAIN_ID:
        result["status"] = "BLOCKED"
        return result

    calls = {
        "name": "0x06fdde03",
        "symbol": "0x95d89b41",
        "decimals": "0x313ce567",
        "total_supply": "0x18160ddd",
    }
    values = {}
    for key, selector in calls.items():
        raw = _read_any(rpcs, "eth_call", [{"to": token, "data": selector}, "latest"])
        values[key] = raw
    decimals = _decode_uint(values["decimals"])
    supply_raw = _decode_uint(values["total_supply"])
    result.update({
        "name": _decode_string(values["name"]),
        "symbol": _decode_string(values["symbol"]),
        "decimals": decimals,
        "total_supply_raw": str(supply_raw),
        "total_supply": supply_raw / (10 ** decimals) if decimals <= 36 else None,
        "status": "CHAIN_AND_ERC20_READS_OK",
    })
    return result
