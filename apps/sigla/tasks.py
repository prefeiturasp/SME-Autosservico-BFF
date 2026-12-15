"""Celery tasks da integração de métricas do SIGLA.

Só o contrato completo é gravado. O backend isola a falha por bloco e
devolve o bloco que falhou como nulo; guardar esse contrato serviria um
bloco vazio até o TTL vencer. Sem gravar, a próxima requisição tenta de
novo (mesma regra do cache do próprio backend).
"""

import logging
from typing import Any

from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from apps.sigla import client
from apps.sigla.constants import BLOCOS
from apps.sigla.constants import CHAVE_CACHE_METRICAS

logger = logging.getLogger("bff_sigla")


def _blocos_nulos(resultado: dict[str, Any]) -> list[str]:
    """Blocos que o backend não conseguiu ler."""
    return [bloco for bloco in BLOCOS if resultado.get(bloco) is None]


@shared_task(name="sigla.atualizar_metricas")
def atualizar_metricas() -> None:
    """Consulta o backend e atualiza o cache das métricas do SIGLA."""
    resultado = client.obter_metricas()
    nulos = _blocos_nulos(resultado)
    if resultado.get("atualizado_em") is None or nulos:
        logger.warning(
            "SIGLA: backend devolveu métricas degradadas (blocos nulos: %s)"
            " — cache não atualizado",
            ", ".join(nulos),
        )
        return
    cache.set(
        CHAVE_CACHE_METRICAS,
        resultado,
        timeout=settings.SIGLA_CACHE_TTL_METRICAS_SECONDS,
    )
