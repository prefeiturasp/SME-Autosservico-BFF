"""Dados estáticos da integração de métricas do SIGLA."""

CAMINHO_METRICAS = "/api/v1/sigla/metricas/"

TIMEOUT_HTTP_SEGUNDOS = 30

CHAVE_CACHE_METRICAS = "sigla:metricas"

# Blocos do contrato, na ordem das seções do painel.
BLOCOS = (
    "convocacao",
    "candidatos",
    "vagas",
    "escolhas",
    "gestao",
    "relatorios",
)
