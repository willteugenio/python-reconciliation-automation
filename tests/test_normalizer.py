from decimal import Decimal

import pytest

from reconciliation.normalizer import categorize, normalize_amount, normalize_date, normalize_kind


def test_normalize_date_br_and_iso():
    assert normalize_date("05/11/2026") == "2026-11-05"
    assert normalize_date("2026-11-07") == "2026-11-07"


def test_normalize_date_invalid():
    with pytest.raises(ValueError):
        normalize_date("32/13/2026")
    with pytest.raises(ValueError):
        normalize_date("")


def test_normalize_amount_dot_and_br_format():
    assert normalize_amount("1250.75") == Decimal("1250.75")
    assert normalize_amount("2.480,00") == Decimal("2480.00")
    assert normalize_amount("1.100,50") == Decimal("1100.50")


def test_normalize_amount_invalid():
    with pytest.raises(ValueError):
        normalize_amount("")
    with pytest.raises(ValueError):
        normalize_amount("abc")


def test_normalize_kind():
    assert normalize_kind("entrada") == "entrada"
    assert normalize_kind("saida") == "saida"
    assert normalize_kind("Receita") == "entrada"
    with pytest.raises(ValueError):
        normalize_kind("outro")


def test_categorize():
    assert categorize("PAGAMENTO FORNECEDOR ALFA") == "fornecedor"
    assert categorize("RECEBIMENTO CLIENTE BETA") == "recebimento"
    assert categorize("ALGO SEM PALAVRA CONHECIDA") == "outros"
