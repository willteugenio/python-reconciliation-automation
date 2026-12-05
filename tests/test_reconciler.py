from decimal import Decimal
from pathlib import Path

from reconciliation.parser import parse_csv
from reconciliation.reconciler import reconcile

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_input.csv"


def test_reconcile_totals_and_duplicates():
    transactions, anomalies = parse_csv(SAMPLE)
    result = reconcile(transactions, anomalies)
    # Após deduplicação: 5 válidas únicas (TX-1001, 1002, 1003, 1004, 1007)
    assert result.count == 5
    assert result.duplicates == ["TX-1001"]
    # Entradas: 2480.00 + 1750.00 + 1100.50 = 5330.50
    assert result.total_in == Decimal("5330.50")
    # Saídas: 1250.75 + 89.90 = 1340.65
    assert result.total_out == Decimal("1340.65")
    assert result.balance == Decimal("3989.85")
    assert len(result.anomalies) == 2


def test_reconcile_empty():
    result = reconcile([])
    assert result.count == 0
    assert result.balance == Decimal("0")
    assert result.duplicates == []
