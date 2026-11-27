"""Configuração do app limpeza."""

from django.apps import AppConfig


class LimpezaConfig(AppConfig):
    """Orquestração das métricas do Limpeza servidas pelo backend."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.limpeza"
    verbose_name = "Limpeza"
