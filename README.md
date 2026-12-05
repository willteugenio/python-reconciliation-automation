# Automação de conciliação financeira em Python

[![CI](https://github.com/willteugenio/python-reconciliation-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/willteugenio/python-reconciliation-automation/actions/workflows/ci.yml)

CLI que lê um CSV de transações, valida, normaliza os campos e gera um relatório de reconciliação. Fiz este projeto a partir do trabalho de conciliação financeira que eu fazia na Finly Tech, onde eu lidava com arquivos de fontes diferentes, cada um com seu formato.

Licença MIT. Ver LICENSE.

## O problema

Arquivos de conciliação chegam de fontes diferentes, com formatos inconsistentes: datas em `DD/MM/YYYY` e `YYYY-MM-DD`, valores em `1234.56` e no formato brasileiro `1.234,56`, colunas com nomes em português, linhas duplicadas e linhas incompletas. Conferir isso à mão é lento, e o erro mais comum é contar o mesmo lançamento duas vezes.

## Como funciona

A tradução das colunas acontece só no parser: `id_transacao, data, descricao, valor, tipo, origem` viram `transaction_id, date, description, amount, kind, source`. O resto do código só conhece o modelo normalizado.

Datas viram ISO `YYYY-MM-DD` e valores viram `Decimal`, para não ter erro de ponto flutuante. A descrição é padronizada em maiúsculas e a categoria é inferida por palavra-chave, por exemplo "fornecedor" ou "recebimento".

Linha inválida não para o processamento. Ela entra no relatório como anomalia, com o número da linha e o motivo, e o resto do arquivo continua. A reconciliação soma entradas e saídas, calcula o saldo e marca duplicatas por `transaction_id`: a primeira ocorrência soma, as demais só são listadas.

O relatório sai em JSON completo ou CSV resumido.

## Como rodar

Local:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest

PYTHONPATH=src python -m reconciliation \
  --input data/sample_input.csv \
  --output out/report.json
```

Para o relatório em CSV:

```bash
PYTHONPATH=src python -m reconciliation \
  --input data/sample_input.csv \
  --output out/report.csv --format csv
```

Com Docker:

```bash
docker build -t reconciliation .
docker run --rm -v "$PWD/out:/app/out" reconciliation \
  --input data/sample_input.csv --output out/report.json
```

Ou `docker compose up`, que gera `out/report.json`.

Testes:

```bash
python -m pytest -q
```

## Exemplo de saída

Rodei a CLI no arquivo de exemplo (`data/sample_input.csv`, 8 linhas, dados fictícios). Trecho real do `out/report.json` gerado, com a primeira transação. O arquivo completo tem as 5 transações válidas.

```json
{
  "resumo": {
    "transacoes_validas": 5,
    "entradas": 3,
    "saidas": 2,
    "total_entradas": "5330.50",
    "total_saidas": "1340.65",
    "saldo": "3989.85"
  },
  "duplicatas": [
    "TX-1001"
  ],
  "anomalias": [
    "linha 7: data vazia",
    "linha 8: valor vazio"
  ],
  "transacoes": [
    {
      "id": "TX-1001",
      "data": "2026-11-05",
      "descricao": "PAGAMENTO FORNECEDOR ALFA",
      "valor": "1250.75",
      "tipo": "saida",
      "categoria": "fornecedor",
      "origem": "arquivo_banco_a.csv"
    }
  ]
}
```

O arquivo tem 5 transações válidas únicas (TX-1001, TX-1002, TX-1003, TX-1004, TX-1007), 1 duplicata (TX-1001 repetida) e 2 anomalias (TX-1005 sem data, TX-1006 sem valor).

Totais: entradas 5330.50 (2480.00 + 1750.00 + 1100.50), saídas 1340.65 (1250.75 + 89.90), saldo 3989.85.

## Limitações

- Os dados de exemplo são fictícios. Não há dados reais de clientes aqui.
- A categoria é inferida por palavra-chave. É um chute razoável, não uma classificação confiável, e erra com descrições fora do vocabulário conhecido.
- Só aceito um arquivo CSV por execução. Não há banco de dados nem conciliação entre vários arquivos.
- Não testei o Docker neste ambiente, porque o Docker não está instalado aqui. O Dockerfile e o compose estão escritos, mas não rodei.

## Próximos passos

- Testar a build Docker e registrar o resultado aqui.
- Aceitar mais de um arquivo de entrada e conciliar entre eles.
- Trocar a inferência de categoria por uma regra configurável, em vez de palavras-chave fixas no código.

## Stack e estrutura

Python 3.12, só biblioteca padrão em produção. Testes com pytest, Docker e GitHub Actions.

```
src/reconciliation/
  models.py       Transaction e ReconciliationResult
  normalizer.py   datas, valores, descrições, categorias
  parser.py       leitura e validação do CSV, tradução de colunas
  reconciler.py   totais e detecção de duplicatas
  report.py       relatório JSON e CSV
  cli.py          argparse, logging, códigos de saída
tests/            pytest: normalizer, parser, reconciler, report
data/sample_input.csv   dados fictícios de demonstração
```
