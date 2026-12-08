from decimal import Decimal
from hydra.safety import TransactionIntent, evaluate_transaction

def intent():
    return TransactionIntent(1, "0xabc", "0xtoken1", "0xtoken2", Decimal("1"), Decimal("10"))

def test_live_trading_defaults_to_disabled():
    result = evaluate_transaction(intent())
    assert result.allowed is False
    assert "disabled" in result.reason.lower()

def test_even_allowlisted_intent_cannot_execute_without_implementation():
    result = evaluate_transaction(intent(), live_trading_enabled=True, approved_chains=frozenset({1}), approved_wallets=frozenset({"0xabc"}), max_trade_usd=Decimal("100"), daily_limit_usd=Decimal("100"))
    assert result.allowed is False
    assert "not implemented" in result.reason.lower()
