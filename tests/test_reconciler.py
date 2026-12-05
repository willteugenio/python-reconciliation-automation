from decimal import Decimal
from pathlib import Path

from reconciliation.parser import parse_csv
from reconciliation.reconciler import reconcile

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_input.csv"


def test_reconcile_totals_and_duplicates():
    transactions, anomalies = parse_csv(SAMPLE)
    result = reconcile(transactions, anomalies)
    assert result.count == 5
    assert result.duplicates == ["TX-1001"]
    assert result.total_in == Decimal("5330.50")
    assert result.total_out == Decimal("1340.65")
    assert result.balance == Decimal("3989.85")
    assert len(result.anomalies) == 2


def test_reconcile_empty():
    result = reconcile([])
    assert result.count == 0
    assert result.balance == Decimal("0")
    assert result.duplicates == []
