"""Reconciliação: totais, duplicatas e anomalias."""
from __future__ import annotations

from collections import Counter
from decimal import Decimal

from .models import ReconciliationResult, Transaction


def reconcile(transactions: list[Transaction], anomalies: list[str] | None = None) -> ReconciliationResult:
    """Soma entradas/saídas e detecta duplicatas por transaction_id.

    Duplicata = mesmo ``transaction_id`` aparecendo mais de uma vez.
    A primeira ocorrência entra nos totais; as demais são listadas
    em ``duplicates`` e não somam de novo — evita contar o mesmo
    lançamento duas vezes, o erro mais comum em conciliação manual.
    """
    result = ReconciliationResult(anomalies=list(anomalies or []))
    seen: Counter[str] = Counter()

    for tx in transactions:
        seen[tx.transaction_id] += 1
        if seen[tx.transaction_id] > 1:
            result.duplicates.append(tx.transaction_id)
            continue
        result.transactions.append(tx)
        if tx.kind == "entrada":
            result.total_in += tx.amount
            result.count_in += 1
        else:
            result.total_out += tx.amount
            result.count_out += 1

    return result
