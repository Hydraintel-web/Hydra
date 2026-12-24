from hydra.bootybucks import _decode_string


def test_decode_dynamic_abi_string():
    value = b"HYDRA"
    encoded = (
        (32).to_bytes(32, "big")
        + len(value).to_bytes(32, "big")
        + value.ljust(32, b"\x00")
    )
    assert _decode_string("0x" + encoded.hex()) == "HYDRA"


def test_decode_short_or_malformed_string_is_empty():
    assert _decode_string("0x") == ""
    assert _decode_string("0x" + "00" * 40) == ""
