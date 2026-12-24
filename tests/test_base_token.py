from __future__ import annotations

import pytest

from hydra.base_token import (
    DEFAULT_HYDRA_POOL,
    DEFAULT_HYDRA_TOKEN,
    ChainReadError,
    _abi_string,
    _address,
    _uint,
    _signed_word,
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
