"""Append-only SQLite ledger for internal marketplace credits and cash events."""

import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path


class LedgerError(ValueError):
    pass


class Ledger:
    def __init__(self, database_path: Path | str):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS ledger_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    account TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    entry_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            db.execute(
                "CREATE INDEX IF NOT EXISTS idx_ledger_account ON ledger_entries(account)"
            )

    def post(
        self,
        *,
        idempotency_key: str,
        account: str,
        currency: str,
        amount: Decimal | str,
        entry_type: str,
        description: str,
    ) -> int:
        required = (idempotency_key, account, currency, description)
        if not all(value and value.strip() for value in required):
            raise LedgerError(
                "Idempotency key, account, currency, and description are required."
            )
        if entry_type not in {"credit", "debit", "income", "expense"}:
            raise LedgerError("Unsupported entry type.")
        try:
            value = Decimal(str(amount))
        except (InvalidOperation, ValueError) as exc:
            raise LedgerError("Amount must be a valid decimal.") from exc
        if not value.is_finite() or value <= 0:
            raise LedgerError("Amount must be finite and greater than zero.")

        with self._connect() as db:
            try:
                cursor = db.execute(
                    """
                    INSERT INTO ledger_entries
                    (idempotency_key, account, currency, amount, entry_type, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        idempotency_key,
                        account,
                        currency,
                        str(value),
                        entry_type,
                        description,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise LedgerError(
                    "Duplicate idempotency key; entry was not posted twice."
                ) from exc
            return int(cursor.lastrowid)

    def entries(self, limit: int = 100) -> list[dict]:
        if not 1 <= limit <= 1000:
            raise LedgerError("Limit must be between 1 and 1000.")
        with self._connect() as db:
            rows = db.execute(
                "SELECT * FROM ledger_entries ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def balance(self, account: str, currency: str) -> Decimal:
        with self._connect() as db:
            rows = db.execute(
                """
                SELECT entry_type, amount
                FROM ledger_entries
                WHERE account = ? AND currency = ?
                """,
                (account, currency),
            ).fetchall()
        total = Decimal("0")
        for row in rows:
            amount = Decimal(row["amount"])
            total += amount if row["entry_type"] in {"credit", "income"} else -amount
        return total
