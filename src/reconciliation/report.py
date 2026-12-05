"""Geração do relatório de reconciliação (JSON e CSV)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .models import ReconciliationResult


def to_dict(result: ReconciliationResult) -> dict:
    """Representação serializável do resultado."""
    return {
        "resumo": {
            "transacoes_validas": result.count,
            "entradas": result.count_in,
            "saidas": result.count_out,
            "total_entradas": str(result.total_in),
            "total_saidas": str(result.total_out),
            "saldo": str(result.balance),
        },
        "duplicatas": sorted(set(result.duplicates)),
        "anomalias": result.anomalies,
        "transacoes": [
            {
                "id": tx.transaction_id,
                "data": tx.date,
                "descricao": tx.description,
                "valor": str(tx.amount),
                "tipo": tx.kind,
                "categoria": tx.category,
                "origem": tx.source,
            }
            for tx in result.transactions
        ],
    }


def write_json(result: ReconciliationResult, path: str | Path) -> Path:
    """Escreve o relatório completo em JSON."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(to_dict(result), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def write_csv_summary(result: ReconciliationResult, path: str | Path) -> Path:
    """Escreve um resumo em CSV (uma linha por transação válida)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "data", "descricao", "valor", "tipo", "categoria", "origem"])
        for tx in result.transactions:
            writer.writerow([tx.transaction_id, tx.date, tx.description, tx.amount, tx.kind, tx.category, tx.source])
    return target
