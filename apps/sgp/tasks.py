"""Celery tasks da integração de métricas do SGP.

O retry de transporte já é feito dentro de ``apps.sgp.client``; a task
apenas consulta o backend e grava o resultado no cache. Se falhar, a
chave de cache continua ausente e a próxima requisição tenta de novo.
"""

from typing import Any

from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from apps.sgp import client
from apps.sgp import periodo
from apps.sgp.constants import BLOCOS_METRICAS
from apps.sgp.constants import CHAVE_CACHE_PERIODOS
from apps.sgp.constants import LIMITE_TEMPO_TASK_SEGUNDOS
from apps.sgp.constants import SEGMENTO_FUNDAMENTAL_MEDIO
from apps.sgp.constants import chave_cache_metricas


def _degradado(resultado: dict[str, Any]) -> bool:
    """Indica se o backend devolveu o contrato sem algum bloco."""
    return resultado.get("atualizado_em") is None or any(
        resultado.get(bloco) is None for bloco in BLOCOS_METRICAS
    )


@shared_task(
    name="sgp.atualizar_metricas",
    time_limit=LIMITE_TEMPO_TASK_SEGUNDOS,
)
def atualizar_metricas(
    ano_letivo: int,
    segmento: str,
    semestre: int | None,
    bimestre: int,
) -> None:
    """Consulta o backend e atualiza o cache das métricas do SGP.

    Contrato com bloco faltando fica pouco tempo no cache, para o painel se
    recuperar sozinho em vez de ficar uma hora sem o bloco.
    """
    resultado = client.obter_metricas(ano_letivo, segmento, semestre, bimestre)
    ttl = (
        settings.SGP_CACHE_TTL_DEGRADADO_SECONDS
        if _degradado(resultado)
        else settings.SGP_CACHE_TTL_METRICAS_SECONDS
    )
    cache.set(
        chave_cache_metricas(ano_letivo, segmento, semestre, bimestre),
        resultado,
        timeout=ttl,
    )


@shared_task(name="sgp.atualizar_periodos")
def atualizar_periodos() -> None:
    """Consulta o backend e atualiza o cache das opções de período."""
    cache.set(
        CHAVE_CACHE_PERIODOS,
        client.obter_periodos(),
        timeout=settings.SGP_CACHE_TTL_PERIODOS_SECONDS,
    )


@shared_task(
    name="sgp.aquecer_periodo_corrente",
    time_limit=LIMITE_TEMPO_TASK_SEGUNDOS,
)
def aquecer_periodo_corrente() -> None:
    """Mantém quente o cache do bimestre corrente (via beat).

    Só Fundamental/Médio, que é o padrão do painel. A EJA vai sob demanda.
    """
    ano_letivo, bimestre = periodo.periodo_corrente()
    atualizar_metricas(ano_letivo, SEGMENTO_FUNDAMENTAL_MEDIO, None, bimestre)
