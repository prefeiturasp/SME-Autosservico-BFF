"""Testes da view de métricas do SIGLA."""

from typing import Any
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

from apps.sigla.constants import CHAVE_CACHE_METRICAS
from apps.sigla.fallback import metricas_indisponivel

_CHAVE = "chave-correta"


@pytest.fixture(autouse=True)
def _api_key(settings) -> None:
    """Configura a API Key e começa cada teste com o cache vazio."""
    settings.API_KEY = _CHAVE
    cache.clear()


def _get(api_client: APIClient, **headers):
    return api_client.get(reverse("sigla:metricas"), **headers)


class TestMetricasSiglaView:
    """Testes cobrindo a view de métricas do SIGLA."""

    def test_exige_api_key(self, api_client: APIClient) -> None:
        """Sem API Key, a view retorna 401."""
        assert (
            _get(api_client).status_code == http_status.HTTP_401_UNAUTHORIZED
        )

    def test_cache_quente_devolve_contrato(
        self, api_client: APIClient, contrato_backend: dict[str, Any]
    ) -> None:
        """Com o cache quente, devolve o contrato sem disparar a task."""
        cache.set(CHAVE_CACHE_METRICAS, contrato_backend)

        with patch("apps.sigla.tasks.atualizar_metricas.delay") as mock_delay:
            response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json()["vagas"] == contrato_backend["vagas"]
        mock_delay.assert_not_called()

    def test_relatorios_sem_downloads_nem_formato(
        self, api_client: APIClient, contrato_backend: dict[str, Any]
    ) -> None:
        """O painel não exibe downloads nem formato: o BFF não os repassa."""
        cache.set(CHAVE_CACHE_METRICAS, contrato_backend)

        response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.json()["relatorios"] == {
            "gerados_por_tipo": [
                {
                    "tipo": "LAUDA_VAGAS",
                    "label": "Laudas de Vagas",
                    "value": 52,
                }
            ],
            "total_gerados": 310,
        }

    def test_cache_frio_dispara_task_e_devolve_fallback(
        self, api_client: APIClient
    ) -> None:
        """Com o cache frio, dispara a task e devolve os blocos nulos."""
        with patch("apps.sigla.tasks.atualizar_metricas.delay") as mock_delay:
            response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == metricas_indisponivel()
        mock_delay.assert_called_once_with()

    def test_fallback_tem_todos_os_blocos_nulos(self) -> None:
        """O fallback segue o contrato degradado do backend."""
        assert metricas_indisponivel() == {
            "atualizado_em": None,
            "convocacao": None,
            "candidatos": None,
            "vagas": None,
            "escolhas": None,
            "gestao": None,
            "relatorios": None,
        }
