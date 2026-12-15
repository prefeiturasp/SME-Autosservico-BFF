"""Cliente HTTP para o backend de métricas do Limpeza.

Só deve ser chamado a partir de ``apps/limpeza/tasks.py``; a view só
lê o cache. O retry de transporte vive em ``apps.core.client_backend``.
"""

import logging
from typing import Any

from apps.core import client_backend
from apps.core.client_backend import BackendMetricasError
from apps.limpeza.constants import CAMINHO_METRICAS
from apps.limpeza.constants import TIMEOUT_HTTP_SEGUNDOS

__all__ = ["BackendMetricasError", "obter_metricas"]

logger = logging.getLogger("bff_limpeza")


def obter_metricas() -> dict[str, Any]:
    """Busca as métricas do Limpeza no backend do autosserviço."""
    return client_backend.obter_metricas(
        CAMINHO_METRICAS,
        rotulo="Limpeza",
        logger=logger,
        timeout=TIMEOUT_HTTP_SEGUNDOS,
    )
