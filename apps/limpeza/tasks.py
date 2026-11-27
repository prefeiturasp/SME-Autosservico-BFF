"""Celery tasks da integração de métricas do Limpeza.

Contrato degradado (``atualizado_em`` nulo, por falha de banco) não é
gravado: a próxima requisição tenta de novo, em vez de servir blocos
nulos até o TTL vencer.
"""

import logging

from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from apps.limpeza import client
from apps.limpeza.constants import CHAVE_CACHE_METRICAS

logger = logging.getLogger("bff_limpeza")


@shared_task(name="limpeza.atualizar_metricas")
def atualizar_metricas() -> None:
    """Consulta o backend e atualiza o cache das métricas do Limpeza."""
    resultado = client.obter_metricas()
    if resultado.get("atualizado_em") is None:
        logger.warning(
            "Limpeza: backend devolveu métricas degradadas "
            "(atualizado_em nulo) — cache não atualizado"
        )
        return
    cache.set(
        CHAVE_CACHE_METRICAS,
        resultado,
        timeout=settings.LIMPEZA_CACHE_TTL_METRICAS_SECONDS,
    )
