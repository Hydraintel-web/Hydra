#!/usr/bin/env python3
"""Read-only source-to-runtime-bytecode comparison for the existing HYDRA token.

This script never signs, simulates, approves, or broadcasts transactions.
It compiles the archived Standard JSON input and compares non-immutable runtime
bytes against eth_getCode. Solidity immutable-reference ranges are masked on both
sides because each immutable has its own constructor-derived value.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_CHAIN_ID = 8453
TOKEN = "0x315d11bfb5595f6b1BEA50fF78d0AD6998263d91"
DEFAULT_RPCS = ("https://mainnet.base.org", "https://base-rpc.publicnode.com")
ALLOWED_HOSTS = {"mainnet.base.org", "base-rpc.publicnode.com"}
ORIGINAL_ADMIN_SELECTOR = "0x1c7b2ff4"


class VerificationError(RuntimeError):
    pass


def mask_immutables(bytecode_hex: str, references: dict[str, list[dict[str, int]]]) -> str:
    """Zero compiler-declared immutable ranges before comparing runtime logic."""
    code = bytearray.fromhex(bytecode_hex.removeprefix("0x"))
    for ranges in references.values():
        for ref in ranges:
            start = ref["start"]
            length = ref["length"]
            if length <= 0 or start < 0 or start + length > len(code):
                raise VerificationError("Compiler immutable reference is outside deployed bytecode.")
            code[start:start + length] = b"\\x00" * length
    return code.hex()


def decode_abi_string(value: str) -> str:
    raw = bytes.fromhex(value.removeprefix("0x"))
    if len(raw) == 32:
        return raw.rstrip(b"\x00").decode("utf-8", errors="replace")
    if len(raw) < 64:
        raise VerificationError("Contract returned malformed string ABI data.")
    offset = int.from_bytes(raw[:32], "big")
    if offset + 32 > len(raw):
        raise VerificationError("Contract returned an invalid string offset.")
    length = int.from_bytes(raw[offset:offset + 32], "big")
    end = offset + 32 + length
    if end > len(raw):
        raise VerificationError("Contract returned truncated string ABI data.")
    return raw[offset + 32:end].decode("utf-8")


def encode_constructor_args(
    name: str,
    symbol: str,
    treasury: str,
    image: str,
    metadata: str,
    context: str,
) -> str:
    """ABI-encode HydraToken(string,string,address,string,string,string)."""
    if not treasury.startswith("0x") or len(treasury) != 42:
        raise VerificationError("Invalid constructor treasury address.")
    address_bytes = bytes.fromhex(treasury[2:])
    values = [name, symbol, image, metadata, context]
    head = []
    tail = bytearray()
    head_size = 6 * 32
    for index in range(6):
        if index == 2:
            head.append(address_bytes.rjust(32, b"\x00"))
            continue
        value = values[index if index < 2 else index - 1].encode("utf-8")
        offset = head_size + len(tail)
        head.append(offset.to_bytes(32, "big"))
        tail.extend(len(value).to_bytes(32, "big"))
        tail.extend(value)
        tail.extend(b"\x00" * ((32 - len(value) % 32) % 32))
    return "0x" + (b"".join(head) + bytes(tail)).hex()


def rpc(url: str, method: str, params: list[Any]) -> Any:
    parsed = urllib.parse.urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.hostname not in ALLOWED_HOSTS
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise VerificationError("RPC URL is not an approved public Base endpoint.")
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode())
    if not isinstance(result, dict) or result.get("error") or "result" not in result:
        raise VerificationError(f"RPC call {method} failed: {result.get('error') if isinstance(result, dict) else 'malformed response'}")
    return result["result"]


def read_rpc(method: str, params: list[Any]) -> Any:
    configured = tuple(
        item.strip()
        for item in os.getenv("HYDRA_BASE_RPC_URLS", "").split(",")
        if item.strip()
    )
    errors = []
    for url in configured or DEFAULT_RPCS:
        try:
            return rpc(url, method, params)
        except Exception as exc:
            errors.append(str(exc))
    raise VerificationError("; ".join(errors))


def compile_standard_json(input_path: Path) -> dict[str, Any]:
    standard = json.loads(input_path.read_text(encoding="utf-8"))
    # Emit only the target contract artifact. The original wildcard output
    # selection serializes every vendored OpenZeppelin artifact and can exceed
    # solcjs stdout limits without adding anything to this comparison.
    standard.setdefault("settings", {})["outputSelection"] = {
        "src/HydraToken.sol": {
            "HydraToken": [
                "evm.deployedBytecode.object",
                "evm.deployedBytecode.immutableReferences",
            ]
        }
    }
    command = ["npx", "--yes", "solc@0.8.24", "--standard-json"]
    # solcjs uses readFileSync(0); a regular file avoids intermittent EAGAIN
    # errors seen when Node reads a large Standard JSON document from a pipe.
    with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as standard_input:
        standard_input.write(json.dumps(standard))
        standard_input.seek(0)
        proc = subprocess.run(
            command,
            stdin=standard_input,
            text=True,
            capture_output=True,
            timeout=300,
            check=False,
        )
    if proc.returncode != 0:
        raise VerificationError(f"solc failed: {proc.stderr[-4000:]}")
    start = proc.stdout.find("{")
    if start < 0:
        raise VerificationError(f"solc returned no JSON output: {proc.stdout[-2000:]}")
    output = json.loads(proc.stdout[start:])
    errors = [
        item for item in output.get("errors", [])
        if item.get("severity") == "error"
    ]
    if errors:
        raise VerificationError("\n".join(item.get("formattedMessage", str(item)) for item in errors))
    return output


def main() -> int:
    input_path = Path("contracts/verification/HYDRA_STANDARD_JSON_INPUT.json")
    if not input_path.is_file():
        raise VerificationError(f"Missing compiler input: {input_path}")

    chain_id = int(read_rpc("eth_chainId", []), 16)
    if chain_id != BASE_CHAIN_ID:
        raise VerificationError(f"RPC chain ID {chain_id} is not Base Mainnet ({BASE_CHAIN_ID}).")

    implementation_slot = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
    beacon_slot = "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"
    implementation_word = read_rpc("eth_getStorageAt", [TOKEN, implementation_slot, "latest"])
    beacon_word = read_rpc("eth_getStorageAt", [TOKEN, beacon_slot, "latest"])
    implementation = "0x" + implementation_word[-40:]
    beacon = "0x" + beacon_word[-40:]
    code_address = TOKEN
    if int(implementation, 16) != 0:
        code_address = implementation
    elif int(beacon, 16) != 0:
        beacon_implementation = read_rpc(
            "eth_call",
            [{"to": beacon, "data": "0x5c60da1b"}, "latest"],
        )
        if not isinstance(beacon_implementation, str) or len(beacon_implementation) < 66:
            raise VerificationError("EIP-1967 beacon did not return a valid implementation address.")
        code_address = "0x" + beacon_implementation[-40:]

    print(f"EIP-1967 implementation: {implementation}")
    print(f"EIP-1967 beacon: {beacon}")
    print(f"Runtime bytecode address compared: {code_address}")

    onchain_code = read_rpc("eth_getCode", [code_address, "latest"])
    if not isinstance(onchain_code, str) or onchain_code in ("0x", "0x0"):
        raise VerificationError("No deployed runtime bytecode found at the existing HYDRA implementation address.")


    output = compile_standard_json(input_path)
    artifact = output.get("contracts", {}).get("src/HydraToken.sol", {}).get("HydraToken")
    if not artifact:
        raise VerificationError("Compiler output does not contain src/HydraToken.sol:HydraToken.")
    deployed = artifact.get("evm", {}).get("deployedBytecode", {})
    expected = deployed.get("object", "")
    if not expected:
        raise VerificationError("Compiler did not produce deployed runtime bytecode.")
    immutable_references = deployed.get("immutableReferences", {})
    expected_masked = mask_immutables(expected, immutable_references)
    actual = onchain_code.removeprefix("0x").lower()
    actual_masked = mask_immutables(actual, immutable_references)

    print(f"Network: Base ({chain_id})")
    print(f"Token: {TOKEN}")
    print(f"Expected runtime bytes: {len(expected) // 2}")
    print(f"Actual runtime bytes: {len(actual) // 2}")
    immutable_ranges = sum(len(ranges) for ranges in immutable_references.values())
    print(f"Immutable reference ranges excluded: {immutable_ranges}")
    if expected_masked != actual_masked:
        expected_bytes = bytes.fromhex(expected_masked)
        actual_bytes = bytes.fromhex(actual_masked)
        first = next(
            (i for i, (left, right) in enumerate(zip(expected_bytes, actual_bytes, strict=False)) if left != right),
            min(len(expected_bytes), len(actual_bytes)),
        )
        differing = sum(left != right for left, right in zip(expected_bytes, actual_bytes, strict=False))
        print(f"First differing byte offset after immutable masking: {first}")
        print(f"Differing byte positions after immutable masking: {differing}")

        def without_cbor_metadata(code: bytes) -> tuple[bytes, bytes]:
            if len(code) < 3:
                return code, b""
            metadata_length = int.from_bytes(code[-2:], "big")
            metadata_start = len(code) - metadata_length - 2
            if metadata_start < 0:
                return code, b""
            return code[:metadata_start], code[metadata_start:]

        expected_core, expected_meta = without_cbor_metadata(expected_bytes)
        actual_core, actual_meta = without_cbor_metadata(actual_bytes)
        if expected_core == actual_core:
            print("RESULT: NON-IMMUTABLE EXECUTABLE RUNTIME MATCH; CBOR METADATA DIFFERS.")
            print(f"Expected CBOR metadata bytes: {len(expected_meta)}")
            print(f"Actual CBOR metadata bytes: {len(actual_meta)}")
            print("Immutable values were excluded and must be validated separately.")
        else:
            core_first = next(
                (i for i, (left, right) in enumerate(zip(expected_core, actual_core, strict=False)) if left != right),
                min(len(expected_core), len(actual_core)),
            )
            print(f"First executable-code difference offset after immutable masking: {core_first}")
            print("RESULT: NON-IMMUTABLE EXECUTABLE RUNTIME MISMATCH.")
        return 2
    print("RESULT: NON-IMMUTABLE EXECUTABLE RUNTIME MATCH.")
    print("All compiler-declared immutable ranges were excluded from this comparison.")
    print("This is not a complete exact-bytecode verification or a security audit.")
    return 0

    print(f"Network: Base ({chain_id})")
    print(f"Token: {TOKEN}")
    print(f"Original admin read from chain: {original_admin}")
    print(f"Recovered constructor arguments (ABI hex): {constructor_args}")
    print(f"Expected runtime bytes: {len(patched) // 2}")
    print(f"Actual runtime bytes: {len(actual) // 2}")
    if patched.lower() != actual:
        expected_bytes = bytes.fromhex(patched)
        actual_bytes = bytes.fromhex(actual)
        first = next(
            (i for i, (left, right) in enumerate(zip(expected_bytes, actual_bytes, strict=False)) if left != right),
            min(len(expected_bytes), len(actual_bytes)),
        )
        differing = sum(left != right for left, right in zip(expected_bytes, actual_bytes, strict=False))
        print(f"First differing byte offset: {first}")
        print(f"Differing byte positions: {differing}")
        print(f"Expected byte at first difference: {expected_bytes[first:first + 16].hex()}")
        print(f"Actual byte at first difference:   {actual_bytes[first:first + 16].hex()}")

        def without_cbor_metadata(code: bytes) -> tuple[bytes, bytes]:
            if len(code) < 3:
                return code, b""
            metadata_length = int.from_bytes(code[-2:], "big")
            metadata_start = len(code) - metadata_length - 2
            if metadata_start < 0:
                return code, b""
            return code[:metadata_start], code[metadata_start:]

        expected_core, expected_meta = without_cbor_metadata(expected_bytes)
        actual_core, actual_meta = without_cbor_metadata(actual_bytes)
        if expected_core == actual_core:
            print("RESULT: EXECUTABLE RUNTIME MATCH; CBOR METADATA DIFFERS.")
            print(f"Expected CBOR metadata bytes: {len(expected_meta)}")
            print(f"Actual CBOR metadata bytes: {len(actual_meta)}")
            print("Do not claim exact source verification until metadata/compiler settings are reconciled.")
        else:
            core_first = next(
                (i for i, (left, right) in enumerate(zip(expected_core, actual_core, strict=False)) if left != right),
                min(len(expected_core), len(actual_core)),
            )
            print(f"First executable-code difference offset: {core_first}")
            print("RESULT: EXECUTABLE RUNTIME MISMATCH. Do not submit the archived source as verified.")
        return 2
    print("RESULT: EXACT RUNTIME BYTECODE MATCH after immutable substitution.")
    print("This proves source/compiler equivalence for runtime bytecode; it is not a security audit.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (VerificationError, OSError, ValueError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        print(f"VERIFICATION UNAVAILABLE: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
