"""Rotas do app conectaformacao."""

from django.urls import path

from apps.conectaformacao.api.views import MetricasConectaFormacaoView

app_name = "conectaformacao"
urlpatterns = [
    path(
        "conecta-formacao/metricas/",
        MetricasConectaFormacaoView.as_view(),
        name="metricas",
    ),
]
