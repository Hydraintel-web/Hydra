from __future__ import annotations

import pytest

from hydra.base_token import (
    DEFAULT_HYDRA_POOL,
    DEFAULT_HYDRA_TOKEN,
    ChainReadError,
    _abi_string,
    _address,
    _signed_word,
    _uint,
)


def test_existing_hydra_addresses_are_well_formed():
    assert _address(DEFAULT_HYDRA_TOKEN, "token") == DEFAULT_HYDRA_TOKEN
    assert _address(DEFAULT_HYDRA_POOL, "pool") == DEFAULT_HYDRA_POOL


def test_address_rejects_malformed_input():
    with pytest.raises(ChainReadError):
        _address("0x1234", "token")


def test_uint_decodes_abi_word():
    assert _uint("0x" + f"{8453:064x}") == 8453


def test_string_decodes_dynamic_abi_value():
    value = b"HYDRA TOKEN"
    padded = value + b"\x00" * (32 - len(value))
    encoded = "0x" + (32).to_bytes(32, "big").hex()
    encoded += len(value).to_bytes(32, "big").hex()
    encoded += padded.hex()
    assert _abi_string(encoded) == "HYDRA TOKEN"


def test_string_decodes_bytes32_value():
    encoded = "0x" + (b"HYDRA" + b"\x00" * 27).hex()
    assert _abi_string(encoded) == "HYDRA"



def test_signed_int24_decodes_negative_abi_word():
    encoded = "0x" + ((1 << 256) - 1).to_bytes(32, "big").hex()
    assert _signed_word(encoded, 24) == -1


def test_signed_int24_decodes_positive_abi_word():
    assert _signed_word("0x" + f"{123456:064x}", 24) == 123456



def test_patch_immutables_replaces_address_reference():
    from scripts.verify_hydra_bytecode import patch_immutables

    code = "11" * 64
    refs = {"42": [{"start": 0, "length": 32}]}
    admin = "0x" + "ab" * 20
    patched = patch_immutables(code, refs, admin)
    assert patched == ("00" * 12) + ("ab" * 20) + ("11" * 32)


def test_patch_immutables_rejects_invalid_reference_length():
    from scripts.verify_hydra_bytecode import VerificationError, patch_immutables

    with pytest.raises(VerificationError):
        patch_immutables("11" * 64, {"42": [{"start": 0, "length": 12}]}, "0x" + "ab" * 20)



def test_constructor_argument_encoder_handles_dynamic_strings_and_address():
    from scripts.verify_hydra_bytecode import encode_constructor_args

    encoded = encode_constructor_args("HYDRA TOKEN", "HYDRA", "0x" + "ab" * 20, "ipfs://img", "ipfs://meta", "base")
    assert encoded.startswith("0x")
    raw = bytes.fromhex(encoded[2:])
    assert len(raw) % 32 == 0
    assert raw[64:96] == bytes.fromhex("00" * 12 + "ab" * 20)
