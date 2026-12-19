from urllib.error import URLError

import pytest

from hydra import bootybucks, market_data


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "ftp://example.invalid/rpc",
        "http://mainnet.base.org",
        "https://user:secret@mainnet.base.org",
        "https://mainnet.base.org/rpc#fragment",
    ],
)
def test_bootybucks_rejects_unsafe_rpc_urls(url, monkeypatch):
    def no_network(*_args, **_kwargs):
        raise AssertionError("invalid RPC URL reached urlopen")

    monkeypatch.setattr(bootybucks.urllib.request, "urlopen", no_network)
    with pytest.raises(bootybucks.ChainReadError):
        bootybucks._rpc(url, "eth_chainId", [])


@pytest.mark.parametrize(
    ("base_url", "path"),
    [
        ("file:///etc", "/api/v3/ticker/24hr"),
        ("http://api.binance.com", "/api/v3/ticker/24hr"),
        ("https://evil.example", "/api/v3/ticker/24hr"),
        ("https://api.binance.com", "//evil.example/path"),
        ("https://api.binance.com", "/api/v3/private"),
    ],
)
def test_market_data_rejects_unsafe_host_or_endpoint(base_url, path, monkeypatch):
    def no_network(*_args, **_kwargs):
        raise AssertionError("invalid market-data URL reached urlopen")

    monkeypatch.setattr(market_data, "BASE_URL", base_url)
    monkeypatch.setattr(market_data.urllib.request, "urlopen", no_network)
    with pytest.raises(market_data.MarketDataError):
        market_data._get_json(path)
