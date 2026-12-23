"""Configuração do app conectaformacao."""

from django.apps import AppConfig


class ConectaFormacaoConfig(AppConfig):
    """Orquestração das métricas do Conecta Formação servidas pelo backend."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.conectaformacao"
    verbose_name = "Conecta Formação"
