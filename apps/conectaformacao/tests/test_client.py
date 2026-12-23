"""Testes do cliente HTTP de métricas do Conecta Formação."""

from unittest.mock import MagicMock
from unittest.mock import patch

import httpx

from apps.conectaformacao.client import obter_metricas


class TestObterMetricas:
    """Testes cobrindo obter_metricas()."""

    def test_envia_os_filtros_como_query_string(self, settings) -> None:
        """Chama o caminho do Conecta Formação com os filtros recebidos."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        settings.AUTOSSERVICO_BACKEND_API_KEY = "chave"
        resposta = MagicMock(spec=httpx.Response)
        resposta.json.return_value = {"atualizado_em": None}
        filtros = {
            "data_inicio": "2026-11-01",
            "data_fim": "2026-12-01",
            "dre": "108100",
        }

        with patch("apps.core.client_backend.httpx.Client") as mock_cls:
            cliente = MagicMock()
            cliente.__enter__ = MagicMock(return_value=cliente)
            cliente.__exit__ = MagicMock(return_value=False)
            cliente.get.return_value = resposta
            mock_cls.return_value = cliente
            resultado = obter_metricas(filtros)

        assert resultado == {"atualizado_em": None}
        cliente.get.assert_called_once_with(
            "https://backend/api/v1/conecta-formacao/metricas/",
            headers={settings.API_KEY_HEADER: "chave"},
            params=filtros,
        )
