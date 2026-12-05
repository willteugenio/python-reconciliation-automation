"""Leitura e validação do CSV de origem. A tradução das colunas em português para os nomes canônicos acontece aqui, e só aqui."""
from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path

from .models import Transaction
from .normalizer import categorize, normalize_amount, normalize_date, normalize_description, normalize_kind

COLUMN_MAP = {
    "id_transacao": "transaction_id",
    "transaction_id": "transaction_id",
    "data": "date",
    "date": "date",
    "descricao": "description",
    "description": "description",
    "valor": "amount",
    "amount": "amount",
    "tipo": "kind",
    "type": "kind",
    "kind": "kind",
    "origem": "source",
    "source": "source",
}

REQUIRED = ("transaction_id", "date", "description", "amount", "kind")


def parse_csv(path: str | Path) -> tuple[list[Transaction], list[str]]:
    """Devolve (transações válidas, anomalias). Linhas inválidas não interrompem o processamento: são registradas com número da linha e motivo, e descartadas."""
    transactions: list[Transaction] = []
    anomalies: list[str] = []

    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return [], ["arquivo vazio ou sem cabeçalho"]
        normalized_fields = [COLUMN_MAP.get(name.strip().lower(), name.strip().lower()) for name in reader.fieldnames]
        missing = [col for col in REQUIRED if col not in normalized_fields]
        if missing:
            return [], [f"colunas obrigatórias ausentes: {', '.join(missing)}"]

        for line_no, raw_row in enumerate(reader, start=2):
            row = {COLUMN_MAP.get(k.strip().lower(), k.strip().lower()): (v or "") for k, v in raw_row.items() if k}
            try:
                date = normalize_date(row["date"])
                amount = normalize_amount(row["amount"])
                kind = normalize_kind(row["kind"])
                description = normalize_description(row["description"])
                transaction_id = row["transaction_id"].strip()
                if not transaction_id:
                    raise ValueError("id_transacao vazio")
                transactions.append(
                    Transaction(
                        transaction_id=transaction_id,
                        date=date,
                        description=description,
                        amount=Decimal(amount),
                        kind=kind,
                        source=row.get("source", "").strip(),
                        category=categorize(description),
                    )
                )
            except ValueError as exc:
                anomalies.append(f"linha {line_no}: {exc}")

    return transactions, anomalies
