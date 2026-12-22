"""Serializers da API do app conectaformacao.

Refletem o contrato de métricas servido pelo backend do autosserviço. O
BFF apenas orquestra/cacheia esse contrato — os campos e nomes seguem os
do backend. ``ConectaFormacaoFiltrosQuerySerializer`` valida a query string
antes de ela virar chave de cache.
"""

from typing import Any

from rest_framework import serializers


class ConectaFormacaoFiltrosQuerySerializer(serializers.Serializer):
    """Filtros da query string, todos opcionais.

    ``data_inicio`` e ``data_fim`` formam a janela ``[data_inicio,
    data_fim)``: o fim é exclusivo (novembro inteiro é ``2026-11-01`` a
    ``2026-12-01``). Sem as datas, vale o mês corrente. ``dre`` é o código
    EOL da DRE.
    """

    data_inicio = serializers.DateField(required=False)
    data_fim = serializers.DateField(required=False)
    dre = serializers.RegexField(r"^\d{6}$", required=False)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Exige o par de datas completo e em ordem."""
        inicio = attrs.get("data_inicio")
        fim = attrs.get("data_fim")
        if (inicio is None) != (fim is None):
            raise serializers.ValidationError(
                "Informe data_inicio e data_fim juntas."
            )
        if inicio is not None and inicio >= fim:
            raise serializers.ValidationError(
                "data_inicio deve ser anterior a data_fim."
            )
        return attrs


class ConectaFormacaoFiltrosAplicadosSerializer(serializers.Serializer):
    """Filtros aplicados: janela resolvida, período anterior e DRE.

    A janela vem nula só no fallback de cache frio sem datas na requisição.
    """

    data_inicio = serializers.CharField(allow_null=True)
    data_fim = serializers.CharField(allow_null=True)
    periodo_anterior_inicio = serializers.CharField(allow_null=True)
    dre = serializers.CharField(allow_null=True)


class ConectaFormacaoDreSerializer(serializers.Serializer):
    """DRE oferecida no filtro da tela (código EOL e rótulos)."""

    codigo = serializers.CharField()
    abreviacao = serializers.CharField(allow_blank=True)
    nome = serializers.CharField(allow_blank=True)


class ConectaFormacaoUsuariosSerializer(serializers.Serializer):
    """Usuários com login nos últimos 30 dias e total de cadastrados."""

    acessaram_30_dias = serializers.IntegerField()
    cadastrados = serializers.IntegerField()


class ConectaFormacaoSituacaoSerializer(serializers.Serializer):
    """Quantidade do período em uma situação."""

    situacao = serializers.IntegerField()
    descricao = serializers.CharField()
    quantidade = serializers.IntegerField()


class ConectaFormacaoTotaisSerializer(serializers.Serializer):
    """Totais de propostas ou de inscrições e a distribuição por situação."""

    periodo = serializers.IntegerField()
    periodo_anterior = serializers.IntegerField()
    historico = serializers.IntegerField()
    por_situacao = ConectaFormacaoSituacaoSerializer(many=True)


class MetricasConectaFormacaoSerializer(serializers.Serializer):
    """Contrato de métricas do Conecta Formação entregue ao Frontend."""

    atualizado_em = serializers.CharField(allow_null=True)
    filtros = ConectaFormacaoFiltrosAplicadosSerializer()
    dres = ConectaFormacaoDreSerializer(many=True, allow_null=True)
    usuarios = ConectaFormacaoUsuariosSerializer(allow_null=True)
    propostas = ConectaFormacaoTotaisSerializer(allow_null=True)
    inscricoes = ConectaFormacaoTotaisSerializer(allow_null=True)
