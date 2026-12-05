# Automação de conciliação financeira em Python

CLI que lê um CSV de transações, valida, normaliza os campos e gera
um relatório de reconciliação — inspirada no trabalho real de
conciliação financeira feito na Finly Tech (ferramentas de tradução de
arquivo de conciliação, levantamento de requisitos e testes de
performance).

> **Dados:** o arquivo `data/sample_input.csv` é **fictício**, criado
> apenas para demonstração. Não contém dados reais de clientes.

## Problema

Arquivos de conciliação chegam de fontes diferentes, com formatos
inconsistentes: datas em `DD/MM/YYYY` e `YYYY-MM-DD`, valores em
`1234.56` e no formato brasileiro `1.234,56`, colunas com nomes em
português, linhas duplicadas e linhas incompletas. Conferir isso à mão
é lento e propenso a erro — o erro mais comum é contar o mesmo
lançamento duas vezes.

## Solução

- **Tradução de colunas:** `id_transacao, data, descricao, valor, tipo,
  origem` → modelo canônico (`transaction_id, date, description,
  amount, kind, source`). A tradução acontece só no parser.
- **Normalização:** datas para ISO `YYYY-MM-DD`, valores para
  `Decimal` (sem erro de ponto flutuante), descrições padronizadas e
  categoria inferida por palavra-chave.
- **Validação sem interromper:** linhas inválidas são registradas como
  anomalias (com número da linha e motivo) e descartadas; o resto do
  arquivo continua sendo processado.
- **Reconciliação:** soma entradas e saídas, calcula o saldo e detecta
  duplicatas por `transaction_id`. A primeira ocorrência soma; as
  demais são listadas e não somam de novo.
- **Relatório:** JSON completo ou CSV resumido, com totais,
  duplicatas, anomalias e as transações válidas.

## Como rodar

### Local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest

PYTHONPATH=src python -m reconciliation \
  --input data/sample_input.csv \
  --output out/report.json

cat out/report.json
```

Para o relatório em CSV:

```bash
PYTHONPATH=src python -m reconciliation \
  --input data/sample_input.csv \
  --output out/report.csv --format csv
```

### Com Docker

```bash
docker build -t reconciliation .
docker run --rm -v "$PWD/out:/app/out" reconciliation \
  --input data/sample_input.csv --output out/report.json
```

Ou com Compose (gera `out/report.json`):

```bash
docker compose up
```

### Testes

```bash
python -m pytest -q
```

## Resultado esperado no arquivo de exemplo

O `data/sample_input.csv` tem 8 linhas:

| Situação | Linhas |
| --- | --- |
| Válidas únicas | 5 (TX-1001, TX-1002, TX-1003, TX-1004, TX-1007) |
| Duplicata | 1 (TX-1001 repetida) |
| Inválidas (anomalias) | 2 (TX-1005 sem data, TX-1006 sem valor) |

Totais do relatório:

- Total entradas: **5330.50** (2480.00 + 1750.00 + 1100.50)
- Total saídas: **1340.65** (1250.75 + 89.90)
- Saldo: **3989.85**

## Stack

Python 3.12, apenas biblioteca padrão em produção, pytest, Docker,
GitHub Actions (testes + execução da CLI no exemplo).

## Estrutura

```
src/reconciliation/
  models.py       # Transaction e ReconciliationResult
  normalizer.py   # datas, valores, descrições, categorias
  parser.py       # leitura e validação do CSV, tradução de colunas
  reconciler.py   # totais e detecção de duplicatas
  report.py       # relatório JSON e CSV
  cli.py          # argparse, logging, códigos de saída
tests/            # pytest: normalizer, parser, reconciler, report
data/sample_input.csv   # dados fictícios de demonstração
```
