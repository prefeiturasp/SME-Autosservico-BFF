"""Testes da view de métricas do Limpeza."""

from typing import Any
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

from apps.limpeza.constants import CHAVE_CACHE_METRICAS
from apps.limpeza.fallback import metricas_indisponivel

_CHAVE = "chave-correta"


@pytest.fixture(autouse=True)
def _api_key(settings) -> None:
    """Configura a API Key e começa cada teste com o cache vazio."""
    settings.API_KEY = _CHAVE
    cache.clear()


# Contrato no formato entregue pelo backend. Fechamentos, ocorrências e
# contratos seguem o banco de homologação (AB#158716); os valores pagos
# são ilustrativos, porque lá não há boletim de medição.
_CONTRATO: dict[str, Any] = {
    "atualizado_em": "2026-11-26T09:28:14.457864+00:00",
    "fechamentos": {
        "total": 1,
        "automatico_atendido": 0,
        "automatico_nao_atendido": 0,
        "fiscal_atendido": 0,
        "fiscal_nao_atendido": 1,
    },
    "ocorrencias_por_prestador": [
        {"prestador": "Fundação Instituto de Administração", "ocorrencias": 4}
    ],
    "valores_pagos_no_mes": {
        "ano": 2026,
        "mes": 10,
        "por_prestador": [
            {
                "prestador": "Fundação Instituto de Administração",
                "valor": "4350.50",
            }
        ],
    },
    "contratos": [
        {
            "termo": "TC 01/2023",
            "prestador": "Fundação Instituto de Administração",
            "vigencia": "2024-12-31",
        }
    ],
}


def _get(api_client: APIClient, **headers):
    return api_client.get(reverse("limpeza:metricas"), **headers)


class TestMetricasLimpezaView:
    """Testes cobrindo a view de métricas do Limpeza."""

    def test_exige_api_key(self, api_client: APIClient) -> None:
        """Sem API Key, a view retorna 401."""
        assert (
            _get(api_client).status_code == http_status.HTTP_401_UNAUTHORIZED
        )

    def test_cache_quente_devolve_contrato(
        self, api_client: APIClient
    ) -> None:
        """Com o cache quente, devolve o contrato sem disparar a task."""
        cache.set(CHAVE_CACHE_METRICAS, _CONTRATO)

        with patch(
            "apps.limpeza.tasks.atualizar_metricas.delay"
        ) as mock_delay:
            response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == _CONTRATO
        mock_delay.assert_not_called()

    def test_sem_boletim_o_mes_de_referencia_vem_nulo(
        self, api_client: APIClient
    ) -> None:
        """Sem boletim de medição, ano e mês nulos passam pelo contrato."""
        sem_boletim: dict[str, Any] = {
            "ano": None,
            "mes": None,
            "por_prestador": [],
        }
        cache.set(
            CHAVE_CACHE_METRICAS,
            {**_CONTRATO, "valores_pagos_no_mes": sem_boletim},
        )

        response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json()["valores_pagos_no_mes"] == sem_boletim

    def test_cache_frio_dispara_task_e_devolve_fallback(
        self, api_client: APIClient
    ) -> None:
        """Com o cache frio, dispara a task e devolve os blocos nulos."""
        with patch(
            "apps.limpeza.tasks.atualizar_metricas.delay"
        ) as mock_delay:
            response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == metricas_indisponivel()
        mock_delay.assert_called_once_with()

    def test_fallback_tem_todos_os_blocos_nulos(self) -> None:
        """O fallback segue o contrato degradado do backend."""
        assert metricas_indisponivel() == {
            "atualizado_em": None,
            "fechamentos": None,
            "ocorrencias_por_prestador": None,
            "valores_pagos_no_mes": None,
            "contratos": None,
        }
