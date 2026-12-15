"""Rotas do app sigla."""

from django.urls import path

from apps.sigla.api.views import MetricasSiglaView

app_name = "sigla"
urlpatterns = [
    path(
        "sigla/metricas/",
        MetricasSiglaView.as_view(),
        name="metricas",
    ),
]
