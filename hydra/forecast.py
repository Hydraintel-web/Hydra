"""Transparent short-horizon momentum ranking. This is a heuristic, not trained ML."""
from __future__ import annotations

from typing import Any

from hydra.market_data import get_market_universe

MODEL_VERSION = "momentum-heuristic-v1"


def score_candidate(row: dict[str, Any]) -> dict[str, Any]:
    """Estimate a damped two-hour continuation range from observed 5m candles."""
    change_2h = float(row["change_2h"])
    change_30m = float(row["change_30m"])
    buy_ratio = float(row["taker_buy_ratio_30m"])
    volume = float(row["quote_volume_2h"])
    volatility = max(0.05, float(row["volatility_2h"]))

    # Recent momentum is damped; the 30m term is not treated as a guaranteed continuation.
    expected = 0.35 * change_2h + 0.65 * (2.0 * change_30m)
    expected += max(-0.25, min(0.25, (buy_ratio - 0.5) * 0.5))
    expected = max(-8.0, min(8.0, expected))

    uncertainty = max(0.20, min(6.0, volatility * 1.35))
    lower = expected - uncertainty
    upper = expected + uncertainty
    trend_agreement = (change_2h >= 0 and change_30m >= 0) or (
        change_2h <= 0 and change_30m <= 0
    )
    volume_factor = min(1.0, max(0.0, volume / 20_000_000))
    confidence = 34.0 + 20.0 * volume_factor + (16.0 if trend_agreement else 0.0)
    confidence += 10.0 if buy_ratio >= 0.55 else 0.0
    confidence = round(min(80.0, confidence), 1)

    # Risk-adjusted ranking penalizes volatile assets rather than sorting raw momentum alone.
    rank_score = expected - 0.22 * uncertainty
    return {
        **row,
        "projected_change_2h": round(expected, 3),
        "range_low_2h": round(lower, 3),
        "range_high_2h": round(upper, 3),
        "uncertainty_band": round(uncertainty, 3),
        "confidence": confidence,
        "rank_score": round(rank_score, 3),
        "trend_agreement": trend_agreement,
        "model": MODEL_VERSION,
    }


def get_top_forecasts(limit: int = 10, universe_limit: int = 35) -> list[dict[str, Any]]:
    """Return the top risk-adjusted live candidates from liquid USDT spot pairs."""
    rows = get_market_universe(universe_limit)
    ranked = [score_candidate(row) for row in rows if row["quote_volume_2h"] >= 100_000]
    ranked.sort(key=lambda row: row["rank_score"], reverse=True)
    return ranked[: max(1, min(limit, 10))]
