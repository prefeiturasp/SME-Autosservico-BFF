"""Contrato de fallback das métricas do Conecta Formação.

Usado pela view quando o cache está frio (a task de atualização acabou de
ser disparada em background) — devolve o contrato com os blocos nulos e
os filtros pedidos, sem nenhuma chamada de rede. Quem resolve a janela
(mês corrente, período anterior) é o backend, então aqui ela fica nula
quando não veio na requisição.
"""

from collections.abc import Mapping
from typing import Any


def metricas_indisponivel(filtros: Mapping[str, str]) -> dict[str, Any]:
    """Monta o contrato de métricas com os blocos nulos."""
    return {
        "atualizado_em": None,
        "filtros": {
            "data_inicio": filtros.get("data_inicio"),
            "data_fim": filtros.get("data_fim"),
            "periodo_anterior_inicio": None,
            "dre": filtros.get("dre"),
        },
        "dres": None,
        "usuarios": None,
        "propostas": None,
        "inscricoes": None,
    }
