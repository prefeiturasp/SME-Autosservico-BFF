"""Testes da Celery task do app sigla."""

from typing import Any
from unittest.mock import patch

import pytest
from django.conf import settings
from django.core.cache import cache

from apps.sigla.constants import CHAVE_CACHE_METRICAS
from apps.sigla.tasks import atualizar_metricas


@pytest.fixture(autouse=True)
def _limpar_cache() -> None:
    """Garante que cada teste comece com o cache vazio."""
    cache.clear()


def _executar(contrato: dict[str, Any]) -> None:
    with patch("apps.sigla.client.obter_metricas", return_value=contrato):
        atualizar_metricas()


class TestAtualizarMetricas:
    """Testes cobrindo a task atualizar_metricas."""

    def test_grava_metricas_na_chave(
        self, contrato_backend: dict[str, Any]
    ) -> None:
        """A task grava o contrato do backend na chave do SIGLA."""
        _executar(contrato_backend)

        assert cache.get("sigla:metricas") == contrato_backend

    def test_usa_o_ttl_do_sigla(
        self, contrato_backend: dict[str, Any]
    ) -> None:
        """O contrato expira no TTL configurado para o SIGLA."""
        with patch("apps.sigla.tasks.cache.set") as mock_set:
            _executar(contrato_backend)

        mock_set.assert_called_once_with(
            CHAVE_CACHE_METRICAS,
            contrato_backend,
            timeout=settings.SIGLA_CACHE_TTL_METRICAS_SECONDS,
        )

    def test_nao_grava_contrato_degradado(self) -> None:
        """Se o backend não leu o banco, a chave continua vazia."""
        _executar({"atualizado_em": None})

        assert cache.get(CHAVE_CACHE_METRICAS) is None

    def test_nao_grava_contrato_com_bloco_nulo(
        self, contrato_backend: dict[str, Any]
    ) -> None:
        """Um bloco que falhou no backend não fica servido até o TTL."""
        contrato_backend["vagas"] = None

        _executar(contrato_backend)

        assert cache.get(CHAVE_CACHE_METRICAS) is None
