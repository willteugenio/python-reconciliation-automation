# syntax=docker/dockerfile:1
FROM python:3.12-slim

WORKDIR /app

# Sem dependências externas em produção.
COPY pyproject.toml requirements.txt ./
COPY src ./src
COPY data ./data

# Usuário não-root.
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1

ENTRYPOINT ["python", "-m", "reconciliation"]
CMD ["--help"]
