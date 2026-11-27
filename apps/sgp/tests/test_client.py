"""Testes do cliente HTTP de métricas do SGP."""

from typing import Any
from unittest.mock import MagicMock
from unittest.mock import patch

import httpx
import pytest

from apps.sgp.client import BackendMetricasError
from apps.sgp.client import obter_metricas
from apps.sgp.client import obter_periodos


def _mock_cliente(mock_cls: MagicMock, resposta: MagicMock) -> MagicMock:
    """Configura ``httpx.Client`` mockado como context manager."""
    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.get.return_value = resposta
    mock_cls.return_value = mock_client
    return mock_client


def _resposta_ok(corpo: object) -> MagicMock:
    """Monta uma resposta HTTP bem-sucedida com o corpo informado."""
    resposta = MagicMock(spec=httpx.Response)
    resposta.raise_for_status.return_value = None
    resposta.json.return_value = corpo
    return resposta


class TestObterMetricas:
    """Testes cobrindo obter_metricas()."""

    def test_retorna_o_contrato(self, settings) -> None:
        """Uma resposta JSON de objeto é devolvida como dicionário."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        settings.AUTOSSERVICO_BACKEND_API_KEY = "chave"
        contrato: dict[str, Any] = {"atualizado_em": None, "usuarios": {}}

        with patch("apps.core.client_backend.httpx.Client") as mock_cls:
            _mock_cliente(mock_cls, _resposta_ok(contrato))
            resultado = obter_metricas(2026, "fundamental_medio", None, 2)

        assert resultado == contrato

    @patch("apps.core.client_backend.httpx.Client")
    def test_resposta_nao_json_levanta_erro(
        self, mock_cls: MagicMock, settings
    ) -> None:
        """Um corpo que não é objeto JSON levanta BackendMetricasError."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        _mock_cliente(mock_cls, _resposta_ok(["lista"]))

        with pytest.raises(BackendMetricasError):
            obter_metricas(2026, "fundamental_medio", None, 2)

    def test_retenta_erro_transitorio(self, settings) -> None:
        """Uma falha de conexão é retentada até obter sucesso."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        resposta = _resposta_ok({"ok": True})

        with (
            patch("apps.core.client_backend.time.sleep"),
            patch("apps.core.client_backend.httpx.Client") as mock_cls,
        ):
            cliente = _mock_cliente(mock_cls, resposta)
            cliente.get.side_effect = [httpx.ConnectError("down"), resposta]
            resultado = obter_metricas(2026, "fundamental_medio", None, 2)

        assert resultado == {"ok": True}
        assert cliente.get.call_count == 2

    def test_retenta_status_retriavel_e_esgota(self, settings) -> None:
        """Um 503 é retentado até esgotar as tentativas e então propaga."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        resposta = MagicMock(spec=httpx.Response)
        resposta.raise_for_status.side_effect = httpx.HTTPStatusError(
            "503",
            request=MagicMock(),
            response=MagicMock(status_code=503),
        )

        with (
            patch("apps.core.client_backend.time.sleep"),
            patch("apps.core.client_backend.httpx.Client") as mock_cls,
        ):
            cliente = _mock_cliente(mock_cls, resposta)
            with pytest.raises(httpx.HTTPStatusError):
                obter_metricas(2026, "fundamental_medio", None, 2)

        assert cliente.get.call_count == 5

    def test_timeout_nao_e_retentado(self, settings) -> None:
        """Consulta lenta não é repetida: só multiplicaria a carga."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"

        with (
            patch("apps.core.client_backend.time.sleep") as sleep,
            patch("apps.core.client_backend.httpx.Client") as mock_cls,
        ):
            cliente = _mock_cliente(mock_cls, _resposta_ok({}))
            cliente.get.side_effect = httpx.ReadTimeout("lento")
            with pytest.raises(httpx.ReadTimeout):
                obter_metricas(2026, "fundamental_medio", None, 2)

        assert cliente.get.call_count == 1
        sleep.assert_not_called()

    def test_gateway_timeout_nao_e_retentado(self, settings) -> None:
        """Um 504 (proxy desistiu de esperar) também não é repetido."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        resposta = MagicMock(spec=httpx.Response)
        resposta.raise_for_status.side_effect = httpx.HTTPStatusError(
            "504",
            request=MagicMock(),
            response=MagicMock(status_code=504),
        )

        with patch("apps.core.client_backend.httpx.Client") as mock_cls:
            cliente = _mock_cliente(mock_cls, resposta)
            with pytest.raises(httpx.HTTPStatusError):
                obter_metricas(2026, "fundamental_medio", None, 2)

        assert cliente.get.call_count == 1

    @patch("apps.core.client_backend.httpx.Client")
    def test_erro_http_nao_retriavel_propaga_sem_repetir(
        self, mock_cls: MagicMock, settings
    ) -> None:
        """Um 404 não é retentado e propaga o erro."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"
        resposta = MagicMock(spec=httpx.Response)
        resposta.raise_for_status.side_effect = httpx.HTTPStatusError(
            "404",
            request=MagicMock(),
            response=MagicMock(status_code=404),
        )
        cliente = _mock_cliente(mock_cls, resposta)

        with pytest.raises(httpx.HTTPStatusError):
            obter_metricas(2026, "fundamental_medio", None, 2)

        assert cliente.get.call_count == 1


class TestParametros:
    """Cobre os parâmetros repassados ao backend."""

    @pytest.mark.parametrize(
        ("args", "esperado"),
        [
            (
                (2026, "fundamental_medio", None, 2),
                {
                    "ano_letivo": 2026,
                    "bimestre": 2,
                    "segmento": "fundamental_medio",
                },
            ),
            (
                (2026, "eja", 2, 1),
                {
                    "ano_letivo": 2026,
                    "bimestre": 1,
                    "segmento": "eja",
                    "semestre": 2,
                },
            ),
        ],
    )
    def test_metricas_repassam_segmento_e_semestre(
        self,
        settings,
        args: tuple[int, str, int | None, int],
        esperado: dict[str, Any],
    ) -> None:
        """O semestre só vai na query string quando informado (EJA)."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"

        with patch("apps.core.client_backend.httpx.Client") as mock_cls:
            cliente = _mock_cliente(mock_cls, _resposta_ok({}))
            obter_metricas(*args)

        assert cliente.get.call_args.kwargs["params"] == esperado

    def test_periodos_chamam_o_caminho_do_backend(self, settings) -> None:
        """As opções de período vêm de ``/sgp/coped/periodos/``."""
        settings.AUTOSSERVICO_BACKEND_URL = "https://backend"

        with patch("apps.core.client_backend.httpx.Client") as mock_cls:
            cliente = _mock_cliente(mock_cls, _resposta_ok({"periodos": []}))
            resultado = obter_periodos()

        assert resultado == {"periodos": []}
        assert cliente.get.call_args.args[0] == (
            "https://backend/api/v1/sgp/coped/periodos/"
        )
