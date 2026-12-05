"""Normalização de datas, valores e descrições.

Regras, todas testadas:
- Data: aceita ``DD/MM/YYYY`` e ``YYYY-MM-DD``, devolve ISO ``YYYY-MM-DD``.
- Valor: aceita ``1234.56`` e o formato brasileiro ``1.234,56``.
- Descrição: remove espaços extras e padroniza em maiúsculas.
- Categoria: inferida por palavras-chave da descrição.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation

_DATE_FORMATS = ("%d/%m/%Y", "%Y-%m-%d")

_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "fornecedor": ("fornecedor", "pagamento fornecedor"),
    "recebimento": ("recebimento", "cliente"),
    "taxa": ("taxa", "tarifa", "servico"),
    "reembolso": ("reembolso",),
    "material": ("material", "escritorio"),
}


def normalize_date(raw: str) -> str:
    """Converte uma data para ISO 8601. Levanta ValueError se inválida."""
    value = (raw or "").strip()
    if not value:
        raise ValueError("data vazia")
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"data inválida: {raw!r}")


def normalize_amount(raw: str) -> Decimal:
    """Converte um valor para Decimal. Levanta ValueError se inválido."""
    value = (raw or "").strip()
    if not value:
        raise ValueError("valor vazio")
    # Formato brasileiro: 1.234,56 -> 1234.56
    if "," in value:
        value = value.replace(".", "").replace(",", ".")
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"valor inválido: {raw!r}") from exc


def normalize_description(raw: str) -> str:
    """Remove espaços extras e padroniza em maiúsculas."""
    return " ".join((raw or "").split()).upper()


def categorize(description: str) -> str:
    """Inferencia de categoria por palavra-chave (descrição já normalizada)."""
    lowered = description.lower()
    for category, keywords in _CATEGORY_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return category
    return "outros"


def normalize_kind(raw: str) -> str:
    """Normaliza o tipo para 'entrada' ou 'saida'."""
    value = (raw or "").strip().lower()
    if value in {"entrada", "receita", "credito", "crédito", "in"}:
        return "entrada"
    if value in {"saida", "saída", "despesa", "debito", "débito", "out"}:
        return "saida"
    raise ValueError(f"tipo inválido: {raw!r}")
