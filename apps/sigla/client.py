"""Cliente HTTP para o backend de métricas do SIGLA.

Só deve ser chamado a partir de ``apps/sigla/tasks.py``; a view só
lê o cache. O retry de transporte vive em ``apps.core.client_backend``.
"""

import logging
from typing import Any

from apps.core import client_backend
from apps.core.client_backend import BackendMetricasError
from apps.sigla.constants import CAMINHO_METRICAS
from apps.sigla.constants import TIMEOUT_HTTP_SEGUNDOS

__all__ = ["BackendMetricasError", "obter_metricas"]

logger = logging.getLogger("bff_sigla")


def obter_metricas() -> dict[str, Any]:
    """Busca as métricas do SIGLA no backend do autosserviço."""
    return client_backend.obter_metricas(
        CAMINHO_METRICAS,
        rotulo="SIGLA",
        logger=logger,
        timeout=TIMEOUT_HTTP_SEGUNDOS,
    )
