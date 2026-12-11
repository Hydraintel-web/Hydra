from decimal import Decimal

from hydra.safety import TransactionIntent, evaluate_transaction


def make_intent(amount=Decimal("1"), value=Decimal("10")):
    return TransactionIntent(1, "0xabc", "0xtoken1", "0xtoken2", amount, value)


def allowlisted_kwargs():
    return {
        "live_trading_enabled": True,
        "approved_chains": frozenset({1}),
        "approved_wallets": frozenset({"0xabc"}),
        "max_trade_usd": Decimal("100"),
        "daily_limit_usd": Decimal("100"),
    }


def test_live_trading_defaults_to_disabled():
    result = evaluate_transaction(make_intent())
    assert result.allowed is False
    assert "disabled" in result.reason.lower()


def test_even_allowlisted_intent_cannot_execute_without_implementation():
    result = evaluate_transaction(make_intent(), **allowlisted_kwargs())
    assert result.allowed is False
    assert "not implemented" in result.reason.lower()


def test_non_finite_amount_is_rejected_without_exception():
    result = evaluate_transaction(
        make_intent(amount=Decimal("NaN")), **allowlisted_kwargs()
    )
    assert result.allowed is False
    assert "finite" in result.reason.lower()


def test_daily_spend_limit_is_enforced():
    result = evaluate_transaction(
        make_intent(value=Decimal("20")),
        **{**allowlisted_kwargs(), "already_spent_today_usd": Decimal("90")},
    )
    assert result.allowed is False
    assert "daily limit" in result.reason.lower()
