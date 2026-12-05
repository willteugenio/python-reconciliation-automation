import json
from decimal import Decimal
from pathlib import Path

from reconciliation.models import Transaction
from reconciliation.reconciler import reconcile
from reconciliation.report import to_dict, write_csv_summary, write_json


def _sample_result():
    txs = [
        Transaction("TX-1", "2026-11-05", "RECEBIMENTO CLIENTE", Decimal("100.00"), "entrada", category="recebimento"),
        Transaction("TX-2", "2026-11-06", "TAXA", Decimal("10.00"), "saida", category="taxa"),
    ]
    return reconcile(txs)


def test_to_dict_totals():
    data = to_dict(_sample_result())
    assert data["resumo"]["total_entradas"] == "100.00"
    assert data["resumo"]["saldo"] == "90.00"
    assert len(data["transacoes"]) == 2


def test_write_json_and_csv(tmp_path):
    result = _sample_result()
    json_path = write_json(result, tmp_path / "out" / "report.json")
    assert json.loads(json_path.read_text(encoding="utf-8"))["resumo"]["transacoes_validas"] == 2
    csv_path = write_csv_summary(result, tmp_path / "out" / "report.csv")
    lines = csv_path.read_text(encoding="utf-8").strip().splitlines()
    assert lines[0].startswith("id,data,descricao")
    assert len(lines) == 3  # cabeçalho + 2 transações
