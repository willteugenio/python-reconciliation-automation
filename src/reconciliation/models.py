"""Modelos de dados — sem dependências externas."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    """Uma transação normalizada, pronta para reconciliação."""

    transaction_id: str
    date: str  # ISO 8601: YYYY-MM-DD
    description: str
    amount: Decimal
    kind: str  # "entrada" | "saida"
    source: str = ""
    category: str = "outros"


@dataclass
class ReconciliationResult:
    """Resultado de uma reconciliação."""

    total_in: Decimal = Decimal("0")
    total_out: Decimal = Decimal("0")
    count_in: int = 0
    count_out: int = 0
    duplicates: list[str] = field(default_factory=list)
    anomalies: list[str] = field(default_factory=list)
    transactions: list[Transaction] = field(default_factory=list)

    @property
    def balance(self) -> Decimal:
        return self.total_in - self.total_out

    @property
    def count(self) -> int:
        return len(self.transactions)
