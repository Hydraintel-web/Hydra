from hydra.forecast import score_candidate


def sample(**overrides):
    row = {
        "symbol": "BTCUSDT",
        "price": 50000.0,
        "change_2h": 1.0,
        "change_30m": 0.4,
        "quote_volume_2h": 20_000_000.0,
        "taker_buy_ratio_30m": 0.6,
        "trades_2h": 10000,
        "volatility_2h": 0.5,
        "high_2h": 50500.0,
        "low_2h": 49500.0,
    }
    row.update(overrides)
    return row


def test_forecast_is_bounded_and_has_uncertainty_range():
    result = score_candidate(sample())
    assert -8.0 <= result["projected_change_2h"] <= 8.0
    assert result["range_low_2h"] < result["projected_change_2h"]
    assert result["range_high_2h"] > result["projected_change_2h"]
    assert 0 <= result["confidence"] <= 80


def test_extreme_momentum_is_clamped():
    result = score_candidate(sample(change_2h=100, change_30m=100))
    assert result["projected_change_2h"] <= 8.0


def test_conflicting_trends_are_flagged():
    result = score_candidate(sample(change_2h=2, change_30m=-1))
    assert result["trend_agreement"] is False
