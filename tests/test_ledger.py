from decimal import Decimal

import pytest

from hydra.ledger import Ledger, LedgerError


def test_ledger_posts_and_calculates_balance(tmp_path):
    ledger = Ledger(tmp_path / "ledger.sqlite3")
    ledger.post(
        idempotency_key="one",
        account="marketplace:user1",
        currency="BB",
        amount=Decimal("12.50"),
        entry_type="credit",
        description="Earned reward",
    )
    ledger.post(
        idempotency_key="two",
        account="marketplace:user1",
        currency="BB",
        amount="2.5",
        entry_type="debit",
        description="Service purchase",
    )
    assert ledger.balance("marketplace:user1", "BB") == Decimal("10.00")


def test_duplicate_idempotency_key_is_rejected(tmp_path):
    ledger = Ledger(tmp_path / "ledger.sqlite3")
    args = {
        "idempotency_key": "same",
        "account": "user1",
        "currency": "BB",
        "amount": "1",
        "entry_type": "credit",
        "description": "Reward",
    }
    ledger.post(**args)
    with pytest.raises(LedgerError, match="Duplicate"):
        ledger.post(**args)


def test_negative_amount_is_rejected(tmp_path):
    ledger = Ledger(tmp_path / "ledger.sqlite3")
    with pytest.raises(LedgerError):
        ledger.post(
            idempotency_key="bad",
            account="user1",
            currency="BB",
            amount="-1",
            entry_type="credit",
            description="Invalid",
        )
