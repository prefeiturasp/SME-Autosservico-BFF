"""Serializers da API do app sigla.

Espelham o contrato do backend, menos ``total_downloads`` e
``por_formato`` dos relatórios: o SIGLA não registra download nem
formato, e o painel não exibe esses itens.
"""

from rest_framework import serializers


class SiglaItemContagemSerializer(serializers.Serializer):
    """Item de uma tabela (rótulo + total)."""

    # ``label`` sombreia ``Field.label`` só na tipagem: em runtime o DRF
    # trata campos declarados. O nome vem do contrato com o backend.
    label = serializers.CharField()  # type: ignore[assignment]
    value = serializers.IntegerField()


class SiglaRelatorioPorTipoSerializer(SiglaItemContagemSerializer):
    """Relatórios gerados de um tipo (código do SIGLA + rótulo + total)."""

    tipo = serializers.CharField()


class SiglaConvocacaoSerializer(serializers.Serializer):
    """Bloco de status geral dos processos de convocação."""

    criadas = serializers.IntegerField()
    em_andamento = serializers.IntegerField()
    finalizadas = serializers.IntegerField()


class SiglaCandidatosSerializer(serializers.Serializer):
    """Bloco de status geral dos candidatos."""

    habilitados = serializers.IntegerField()
    convocados = serializers.IntegerField()
    reconvocados = serializers.IntegerField()
    realizaram_escolha = serializers.IntegerField()
    nao_realizaram_escolha = serializers.IntegerField()
    pendentes_escolha = serializers.IntegerField()
    autorizacoes_publicadas = serializers.IntegerField()
    nao_convocados = serializers.IntegerField()


class SiglaVagasSerializer(serializers.Serializer):
    """Bloco do fluxo de vagas."""

    importadas = serializers.IntegerField()
    disponiveis = serializers.IntegerField()
    preenchidas = serializers.IntegerField()
    remanescentes = serializers.IntegerField()


class SiglaEscolhasSerializer(serializers.Serializer):
    """Bloco de status geral das escolhas e percentual de vagas."""

    realizadas = serializers.IntegerField()
    nao_realizadas = serializers.IntegerField()
    alteradas_acao_judicial = serializers.IntegerField()
    percentual_vagas_preenchidas = serializers.FloatField()


class SiglaGestaoSerializer(serializers.Serializer):
    """Bloco das tabelas de gestão."""

    convocacoes_por_concurso = SiglaItemContagemSerializer(many=True)
    convocacoes_por_cargo = SiglaItemContagemSerializer(many=True)
    convocacoes_por_ano = SiglaItemContagemSerializer(many=True)
    escolhas_por_dre = SiglaItemContagemSerializer(many=True)


class SiglaRelatoriosSerializer(serializers.Serializer):
    """Bloco de relatórios gerados."""

    gerados_por_tipo = SiglaRelatorioPorTipoSerializer(many=True)
    total_gerados = serializers.IntegerField()


class MetricasSiglaSerializer(serializers.Serializer):
    """Contrato de métricas do SIGLA servido pelo BFF."""

    atualizado_em = serializers.CharField(allow_null=True)
    convocacao = SiglaConvocacaoSerializer(allow_null=True)
    candidatos = SiglaCandidatosSerializer(allow_null=True)
    vagas = SiglaVagasSerializer(allow_null=True)
    escolhas = SiglaEscolhasSerializer(allow_null=True)
    gestao = SiglaGestaoSerializer(allow_null=True)
    relatorios = SiglaRelatoriosSerializer(allow_null=True)
