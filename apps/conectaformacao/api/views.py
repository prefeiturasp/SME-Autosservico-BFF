"""Views do app conectaformacao.

Cache-aside por combinação de filtros: a view valida a query string, lê o
cache e, se estiver frio, dispara ``tasks.atualizar_metricas`` e devolve o
fallback na hora. Nunca importa ``apps.conectaformacao.client``.
"""

from typing import Any

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conectaformacao import fallback
from apps.conectaformacao import tasks
from apps.conectaformacao.api.serializers import (
    ConectaFormacaoFiltrosQuerySerializer,
)
from apps.conectaformacao.api.serializers import (
    MetricasConectaFormacaoSerializer,
)
from apps.conectaformacao.constants import chave_cache_metricas
from apps.core.cache import obter_ou_marcar_para_atualizar


class MetricasConectaFormacaoView(APIView):
    """Métricas do Conecta Formação, orquestradas a partir do backend.

    Lê o contrato já consolidado no cache, pela combinação de filtros.
    Quando o cache está frio, dispara ``tasks.atualizar_metricas`` em
    background e devolve imediatamente o contrato de fallback.
    """

    serializer_class = MetricasConectaFormacaoSerializer

    @extend_schema(
        tags=["conectaformacao"],
        summary="Métricas do Conecta Formação",
        operation_id="conectaformacao_metricas",
        parameters=[ConectaFormacaoFiltrosQuerySerializer],
        responses=MetricasConectaFormacaoSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do Conecta Formação."""
        params = ConectaFormacaoFiltrosQuerySerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)
        filtros = {
            nome: str(valor) for nome, valor in params.validated_data.items()
        }

        payload = obter_ou_marcar_para_atualizar(
            chave_cache_metricas(filtros),
            tasks.atualizar_metricas,
            (filtros,),
            ttl_lock=settings.CONECTA_FORMACAO_LOCK_TTL_SECONDS,
        )
        if payload is None:
            payload = fallback.metricas_indisponivel(filtros)

        serializer = self.serializer_class(data=payload)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
