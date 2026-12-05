"""Ferramenta de conciliação financeira.

Lê um CSV de transações, valida, normaliza os campos e gera um
relatório de reconciliação (totais, duplicatas e anomalias).
"""

__all__ = ["models", "parser", "normalizer", "reconciler", "report", "cli"]
__version__ = "0.1.0"
