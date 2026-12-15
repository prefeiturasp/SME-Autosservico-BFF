"""Contrato de fallback das métricas do Limpeza.

Usado pela view quando o cache está frio: devolve os blocos nulos, sem
nenhuma chamada de rede.
"""

from typing import Any


def metricas_indisponivel() -> dict[str, Any]:
    """Monta o contrato de métricas com os blocos nulos."""
    return {
        "atualizado_em": None,
        "fechamentos": None,
        "ocorrencias_por_prestador": None,
        "valores_pagos_no_mes": None,
        "contratos": None,
    }
