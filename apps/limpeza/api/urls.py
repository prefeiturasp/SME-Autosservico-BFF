"""Rotas do app limpeza."""

from django.urls import path

from apps.limpeza.api.views import MetricasLimpezaView

app_name = "limpeza"
urlpatterns = [
    path(
        "limpeza/metricas/",
        MetricasLimpezaView.as_view(),
        name="metricas",
    ),
]
