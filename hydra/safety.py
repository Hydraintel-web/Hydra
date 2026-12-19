"""Fail-closed policy for future on-chain execution integration."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class TransactionIntent:
    chain_id: int
    wallet: str
    token_in: str
    token_out: str
    amount: Decimal
    estimated_value_usd: Decimal


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    allowed: bool
    reason: str


def evaluate_transaction(
    intent: TransactionIntent,
    *,
    live_trading_enabled: bool = False,
    approved_chains: frozenset[int] = frozenset(),
    approved_wallets: frozenset[str] = frozenset(),
    max_trade_usd: Decimal = Decimal("0"),
    daily_limit_usd: Decimal = Decimal("0"),
    already_spent_today_usd: Decimal = Decimal("0"),
) -> PolicyDecision:
    """Default-deny. Passing policy is not a substitute for wallet-owner signing."""
    if not live_trading_enabled:
        return PolicyDecision(False, "Live trading is disabled.")
    if intent.chain_id not in approved_chains:
        return PolicyDecision(False, "Chain is not allowlisted.")
    if not intent.wallet or intent.wallet.lower() not in {
        wallet.lower() for wallet in approved_wallets
    }:
        return PolicyDecision(False, "Wallet is not allowlisted.")
    if not intent.token_in or not intent.token_out:
        return PolicyDecision(False, "Token addresses are required.")
    if intent.token_in.lower() == intent.token_out.lower():
        return PolicyDecision(False, "Input and output tokens must differ.")

    numeric_values = (
        intent.amount,
        intent.estimated_value_usd,
        max_trade_usd,
        daily_limit_usd,
        already_spent_today_usd,
    )
    if any(not value.is_finite() for value in numeric_values):
        return PolicyDecision(False, "All monetary values must be finite.")
    if intent.amount <= 0 or intent.estimated_value_usd <= 0:
        return PolicyDecision(False, "Trade amount and estimated value must be positive.")
    if max_trade_usd <= 0 or daily_limit_usd <= 0 or already_spent_today_usd < 0:
        return PolicyDecision(False, "Spending limits are invalid.")
    if intent.estimated_value_usd > max_trade_usd:
        return PolicyDecision(False, "Trade exceeds the per-transaction limit.")
    if already_spent_today_usd + intent.estimated_value_usd > daily_limit_usd:
        return PolicyDecision(False, "Trade would exceed the daily limit.")

    # Execution is intentionally absent even when every preflight check passes.
    return PolicyDecision(False, "Execution is not implemented. Human wallet signing is required.")
