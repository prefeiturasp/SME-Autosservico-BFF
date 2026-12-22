"""Cliente HTTP para o backend de métricas do Conecta Formação.

Só deve ser chamado a partir de ``apps/conectaformacao/tasks.py`` — a
camada de request síncrona (``apps/conectaformacao/api/views.py``) nunca
importa este módulo, só lê o cache. O retry de transporte vive em
``apps.core.client_backend``.
"""

import logging
from collections.abc import Mapping
from typing import Any

from apps.conectaformacao.constants import CAMINHO_METRICAS
from apps.conectaformacao.constants import TIMEOUT_HTTP_SEGUNDOS
from apps.core import client_backend
from apps.core.client_backend import BackendMetricasError

__all__ = ["BackendMetricasError", "obter_metricas"]

logger = logging.getLogger("bff_conectaformacao")


def obter_metricas(filtros: Mapping[str, str]) -> dict[str, Any]:
    """Busca as métricas do Conecta Formação no backend, com os filtros."""
    return client_backend.obter_metricas(
        CAMINHO_METRICAS,
        rotulo="Conecta Formação",
        logger=logger,
        timeout=TIMEOUT_HTTP_SEGUNDOS,
        parametros=dict(filtros),
    )
