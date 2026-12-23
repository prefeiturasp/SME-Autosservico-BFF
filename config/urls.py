"""URL configuration raiz do projeto SME Autosservico BFF."""

from django.urls import include
from django.urls import path
from drf_spectacular.views import SpectacularAPIView
from drf_spectacular.views import SpectacularSwaggerView

_API_V1 = "api/v1/"

urlpatterns = [
    path(_API_V1, include("apps.core.api.urls", namespace="core")),
    path(_API_V1, include("apps.zabbix.api.urls", namespace="zabbix")),
    path(_API_V1, include("apps.azure.api.urls", namespace="azure")),
    path(_API_V1, include("apps.sigpae.api.urls", namespace="sigpae")),
    path(_API_V1, include("apps.sgp.api.urls", namespace="sgp")),
    path(_API_V1, include("apps.serap.api.urls", namespace="serap")),
    path(_API_V1, include("apps.sigescola.api.urls", namespace="sigescola")),
    path(_API_V1, include("apps.gipe.api.urls", namespace="gipe")),
    path(
        _API_V1, include("apps.bensfisicos.api.urls", namespace="bensfisicos")
    ),
    path(_API_V1, include("apps.sigla.api.urls", namespace="sigla")),
    path(_API_V1, include("apps.limpeza.api.urls", namespace="limpeza")),
    path(
        _API_V1,
        include("apps.conectaformacao.api.urls", namespace="conectaformacao"),
    ),
    path(_API_V1, include("apps.intranet.api.urls", namespace="intranet")),
    path(_API_V1, include("config.api_router")),
    path(f"{_API_V1}schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path(
        f"{_API_V1}docs/",
        SpectacularSwaggerView.as_view(url_name="api-schema"),
        name="api-docs",
    ),
]
