"""Testes da view de métricas do Conecta Formação."""

from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

from apps.conectaformacao.constants import chave_cache_metricas


@pytest.fixture(autouse=True)
def _limpar_cache() -> None:
    """Garante que cada teste comece com o cache vazio."""
    cache.clear()


def _url() -> str:
    """Monta a URL da view de métricas do Conecta Formação."""
    return reverse("conectaformacao:metricas")


_CONTRATO = {
    "atualizado_em": "2026-12-08T10:00:00-03:00",
    "filtros": {
        "data_inicio": "2026-11-01",
        "data_fim": "2026-12-01",
        "periodo_anterior_inicio": "2026-10-01",
        "dre": "108100",
    },
    "dres": [
        {
            "codigo": "108100",
            "abreviacao": "DRE - BT",
            "nome": "Diretoria Regional de Educação Butantã",
        }
    ],
    "usuarios": {"acessaram_30_dias": 11082, "cadastrados": 99932},
    "propostas": {
        "periodo": 35,
        "periodo_anterior": 45,
        "historico": 711,
        "por_situacao": [
            {"situacao": 1, "descricao": "Publicada", "quantidade": 9}
        ],
    },
    "inscricoes": {
        "periodo": 17236,
        "periodo_anterior": 20311,
        "historico": 361467,
        "por_situacao": [
            {"situacao": 1, "descricao": "Confirmada", "quantidade": 11410}
        ],
    },
}

_FILTROS = {
    "data_inicio": "2026-11-01",
    "data_fim": "2026-12-01",
    "dre": "108100",
}


class TestMetricasConectaFormacaoView:
    """Testes cobrindo GET /api/v1/conecta-formacao/metricas/."""

    def test_rota_do_contrato(self) -> None:
        """A rota é a mesma do contrato do backend."""
        assert _url() == "/api/v1/conecta-formacao/metricas/"

    def test_exige_api_key(self, api_client: APIClient) -> None:
        """Sem API Key, a view retorna 401."""
        response = api_client.get(_url())

        assert response.status_code == http_status.HTTP_401_UNAUTHORIZED

    @pytest.mark.parametrize(
        "params",
        [
            {"data_inicio": "2026-01-01"},
            {"data_fim": "2026-01-01"},
            {"data_inicio": "2026-09-22", "data_fim": "2026-01-01"},
            {"data_inicio": "2026-01-01", "data_fim": "2026-01-01"},
            {"dre": "butanta"},
        ],
    )
    def test_filtros_invalidos(
        self, api_client: APIClient, settings, params: dict[str, str]
    ) -> None:
        """Combinações ou formatos inválidos retornam 400, sem task."""
        settings.API_KEY = "chave-correta"

        with patch(
            "apps.conectaformacao.tasks.atualizar_metricas.delay"
        ) as mock_delay:
            response = api_client.get(
                _url(), params, HTTP_X_API_KEY="chave-correta"
            )

        assert response.status_code == http_status.HTTP_400_BAD_REQUEST
        mock_delay.assert_not_called()

    def test_cache_hit_devolve_valor_sem_disparar_task(
        self, api_client: APIClient, settings
    ) -> None:
        """Em cache hit, devolve o contrato cacheado e não dispara task."""
        settings.API_KEY = "chave-correta"
        cache.set(chave_cache_metricas(_FILTROS), _CONTRATO)

        with patch(
            "apps.conectaformacao.tasks.atualizar_metricas.delay"
        ) as mock_delay:
            response = api_client.get(
                _url(), _FILTROS, HTTP_X_API_KEY="chave-correta"
            )

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == _CONTRATO
        mock_delay.assert_not_called()

    def test_cache_miss_dispara_task_e_devolve_fallback(
        self, api_client: APIClient, settings
    ) -> None:
        """Em cache miss, dispara a task com os filtros e devolve fallback."""
        settings.API_KEY = "chave-correta"

        with patch(
            "apps.conectaformacao.tasks.atualizar_metricas.delay"
        ) as mock_delay:
            response = api_client.get(
                _url(), _FILTROS, HTTP_X_API_KEY="chave-correta"
            )

        assert response.status_code == http_status.HTTP_200_OK
        mock_delay.assert_called_once_with(_FILTROS)
        assert response.json() == {
            "atualizado_em": None,
            "filtros": {
                "data_inicio": "2026-11-01",
                "data_fim": "2026-12-01",
                "periodo_anterior_inicio": None,
                "dre": "108100",
            },
            "dres": None,
            "usuarios": None,
            "propostas": None,
            "inscricoes": None,
        }

    def test_sem_filtros_usa_a_chave_padrao(
        self, api_client: APIClient, settings
    ) -> None:
        """Sem filtros, lê o cenário padrão que o beat mantém quente."""
        settings.API_KEY = "chave-correta"
        cache.set(chave_cache_metricas({}), _CONTRATO)

        response = api_client.get(_url(), HTTP_X_API_KEY="chave-correta")

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json()["inscricoes"]["periodo"] == 17236
