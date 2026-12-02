"""Configuração do app sigla."""

from django.apps import AppConfig


class SiglaConfig(AppConfig):
    """Orquestração das métricas do SIGLA servidas pelo backend."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sigla"
    verbose_name = "SIGLA"
