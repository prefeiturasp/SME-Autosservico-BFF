"""Views do app sigla.

Cache-aside: a view só lê o cache e, se estiver frio, dispara
``tasks.atualizar_metricas`` e devolve o fallback na hora. Nunca importa
``apps.sigla.client``.
"""

from typing import Any

from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.cache import obter_ou_marcar_para_atualizar
from apps.sigla import fallback
from apps.sigla import tasks
from apps.sigla.api.serializers import MetricasSiglaSerializer
from apps.sigla.constants import CHAVE_CACHE_METRICAS


class MetricasSiglaView(APIView):
    """Métricas do SIGLA, orquestradas a partir do backend."""

    serializer_class = MetricasSiglaSerializer

    @extend_schema(
        tags=["sigla"],
        summary="Métricas do SIGLA",
        operation_id="sigla_metricas",
        responses=MetricasSiglaSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do SIGLA."""
        payload = obter_ou_marcar_para_atualizar(
            CHAVE_CACHE_METRICAS,
            tasks.atualizar_metricas,
            (),
            ttl_lock=settings.SIGLA_LOCK_TTL_SECONDS,
        )
        if payload is None:
            payload = fallback.metricas_indisponivel()

        serializer = self.serializer_class(data=payload)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
