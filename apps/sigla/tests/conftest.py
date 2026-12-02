"""Fixtures compartilhadas dos testes do app sigla."""

from typing import Any

import pytest

# Recorte do contrato do backend em homologação (27/11/2026).
CONTRATO_BACKEND: dict[str, Any] = {
    "atualizado_em": "2026-11-27T13:05:41.120394+00:00",
    "convocacao": {"criadas": 49, "em_andamento": 24, "finalizadas": 2},
    "candidatos": {
        "habilitados": 13177,
        "convocados": 786,
        "reconvocados": 53,
        "realizaram_escolha": 126,
        "nao_realizaram_escolha": 39,
        "pendentes_escolha": 568,
        "autorizacoes_publicadas": 998,
        "nao_convocados": 12391,
    },
    "vagas": {
        "importadas": 4924,
        "disponiveis": 4926,
        "preenchidas": 104,
        "remanescentes": 4820,
    },
    "escolhas": {
        "realizadas": 126,
        "nao_realizadas": 39,
        "alteradas_acao_judicial": 0,
        "percentual_vagas_preenchidas": 2.5,
    },
    "gestao": {
        "convocacoes_por_concurso": [
            {"label": "PROF ENS FUND II", "value": 4}
        ],
        "convocacoes_por_cargo": [{"label": "PROF ENS FUND II", "value": 4}],
        "convocacoes_por_ano": [{"label": "2026", "value": 786}],
        "escolhas_por_dre": [{"label": "Butantã", "value": 31}],
    },
    "relatorios": {
        "gerados_por_tipo": [
            {"tipo": "LAUDA_VAGAS", "label": "Laudas de Vagas", "value": 52}
        ],
        "total_gerados": 310,
        "total_downloads": None,
        "por_formato": None,
    },
}


@pytest.fixture
def contrato_backend() -> dict[str, Any]:
    """Cópia do contrato do backend, para cada teste alterar à vontade."""
    return {
        chave: (dict(valor) if isinstance(valor, dict) else valor)
        for chave, valor in CONTRATO_BACKEND.items()
    }
