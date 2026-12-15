"""Serializers da API do app limpeza."""

from rest_framework import serializers


class LimpezaFechamentosSerializer(serializers.Serializer):
    """Bloco de fechamentos de ocorrências."""

    total = serializers.IntegerField()
    automatico_atendido = serializers.IntegerField()
    automatico_nao_atendido = serializers.IntegerField()
    fiscal_atendido = serializers.IntegerField()
    fiscal_nao_atendido = serializers.IntegerField()


class LimpezaOcorrenciasPrestadorSerializer(serializers.Serializer):
    """Ocorrências de um prestador de serviço."""

    prestador = serializers.CharField()
    ocorrencias = serializers.IntegerField()


class LimpezaValorPrestadorSerializer(serializers.Serializer):
    """Valor líquido dos boletins de medição de um prestador no mês.

    O valor trafega em texto, com duas casas, para não perder precisão.
    """

    prestador = serializers.CharField()
    valor = serializers.RegexField(r"^-?\d+\.\d{2}$")


class LimpezaValoresPagosSerializer(serializers.Serializer):
    """Bloco de valores pagos no mês de referência (nulo sem boletim)."""

    ano = serializers.IntegerField(allow_null=True)
    mes = serializers.IntegerField(allow_null=True)
    por_prestador = LimpezaValorPrestadorSerializer(many=True)


class LimpezaContratoSerializer(serializers.Serializer):
    """Contrato ativo, com o fim da vigência."""

    termo = serializers.CharField()
    prestador = serializers.CharField()
    vigencia = serializers.DateField(allow_null=True)


class MetricasLimpezaSerializer(serializers.Serializer):
    """Contrato de métricas do Limpeza servido pelo BFF."""

    atualizado_em = serializers.CharField(allow_null=True)
    fechamentos = LimpezaFechamentosSerializer(allow_null=True)
    ocorrencias_por_prestador = LimpezaOcorrenciasPrestadorSerializer(
        many=True, allow_null=True
    )
    valores_pagos_no_mes = LimpezaValoresPagosSerializer(allow_null=True)
    contratos = LimpezaContratoSerializer(many=True, allow_null=True)
