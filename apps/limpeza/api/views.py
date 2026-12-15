"""Views do app limpeza.

Cache-aside: a view só lê o cache e, se estiver frio, dispara
``tasks.atualizar_metricas`` e devolve o fallback na hora. Nunca importa
``apps.limpeza.client``.
"""

from typing import Any

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.cache import obter_ou_marcar_para_atualizar
from apps.limpeza import fallback
from apps.limpeza import tasks
from apps.limpeza.api.serializers import MetricasLimpezaSerializer
from apps.limpeza.constants import CHAVE_CACHE_METRICAS


class MetricasLimpezaView(APIView):
    """Métricas do Limpeza, orquestradas a partir do backend."""

    serializer_class = MetricasLimpezaSerializer

    @extend_schema(
        tags=["limpeza"],
        summary="Métricas do Limpeza",
        operation_id="limpeza_metricas",
        responses=MetricasLimpezaSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do Limpeza."""
        payload = obter_ou_marcar_para_atualizar(
            CHAVE_CACHE_METRICAS,
            tasks.atualizar_metricas,
            (),
            ttl_lock=settings.LIMPEZA_LOCK_TTL_SECONDS,
        )
        if payload is None:
            payload = fallback.metricas_indisponivel()

        serializer = self.serializer_class(data=payload)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
