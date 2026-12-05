from pathlib import Path

from reconciliation.parser import parse_csv

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_input.csv"


def test_sample_file_parses_with_expected_anomalies_and_duplicates():
    transactions, anomalies = parse_csv(SAMPLE)
    # 8 linhas: 1 duplicata (TX-1001, contada 2x no parse) e 2 inválidas
    # (TX-1005 sem data, TX-1006 sem valor) -> 6 transações válidas no parse.
    assert len(transactions) == 6
    assert len(anomalies) == 2
    assert any("linha 7" in a for a in anomalies)  # TX-1005
    assert any("linha 8" in a for a in anomalies)  # TX-1006


def test_sample_ids_and_normalization():
    transactions, _ = parse_csv(SAMPLE)
    by_id = {tx.transaction_id: tx for tx in transactions}
    assert by_id["TX-1002"].date == "2026-11-06"
    assert str(by_id["TX-1002"].amount) == "2480.00"
    assert by_id["TX-1002"].kind == "entrada"
    assert by_id["TX-1003"].category == "taxa"


def test_missing_columns_reported(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("id_transacao,data\nTX-1,01/01/2026\n", encoding="utf-8")
    transactions, anomalies = parse_csv(bad)
    assert transactions == []
    assert anomalies and "colunas obrigatórias ausentes" in anomalies[0]
