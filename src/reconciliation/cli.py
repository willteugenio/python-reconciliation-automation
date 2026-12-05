"""CLI da ferramenta de conciliação.

Uso:
    python -m reconciliation --input data/sample_input.csv --output out/report.json
    python -m reconciliation --input data/sample_input.csv --output out/report.csv --format csv
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .parser import parse_csv
from .reconciler import reconcile
from .report import write_csv_summary, write_json

logger = logging.getLogger("reconciliation")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reconciliation",
        description="Valida, normaliza e reconcilia um CSV de transações financeiras.",
    )
    parser.add_argument("--input", required=True, help="CSV de entrada (ex.: data/sample_input.csv)")
    parser.add_argument("--output", required=True, help="Arquivo de saída do relatório")
    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Formato do relatório (padrão: json)",
    )
    parser.add_argument("--verbose", action="store_true", help="Logs em nível DEBUG")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s %(message)s")

    input_path = Path(args.input)
    if not input_path.is_file():
        logger.error("arquivo de entrada não encontrado: %s", input_path)
        return 2

    transactions, anomalies = parse_csv(input_path)
    result = reconcile(transactions, anomalies)

    output = write_json(result, args.output) if args.format == "json" else write_csv_summary(result, args.output)

    logger.info("transações válidas: %d (entradas: %d, saídas: %d)", result.count, result.count_in, result.count_out)
    logger.info("total entradas: %s | total saídas: %s | saldo: %s", result.total_in, result.total_out, result.balance)
    if result.duplicates:
        logger.warning("duplicatas encontradas: %s", sorted(set(result.duplicates)))
    if result.anomalies:
        logger.warning("anomalias: %d (ver relatório)", len(result.anomalies))
    logger.info("relatório escrito em: %s", output)
    # Código de saída 0 mesmo com anomalias: elas fazem parte do relatório.
    return 0


if __name__ == "__main__":
    sys.exit(main())
