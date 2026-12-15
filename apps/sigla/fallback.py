"""Contrato de fallback das métricas do SIGLA.

Usado pela view quando o cache está frio: devolve os blocos nulos, sem
nenhuma chamada de rede.
"""

from typing import Any

from apps.sigla.constants import BLOCOS


def metricas_indisponivel() -> dict[str, Any]:
    """Monta o contrato de métricas com os blocos nulos."""
    return {"atualizado_em": None, **dict.fromkeys(BLOCOS)}
