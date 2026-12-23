"""Configurações do projeto SME Autosservico BFF.

Arquivo único, lendo todos os valores variáveis do ambiente, conforme o
padrão SME para aplicações Python + Django. Este serviço é um BFF
estritamente *stateless*, focado em orquestração e agregação: não mapeia
tabelas SQL nem possui migrations locais (ver arquitetura C3).
"""

import sys
from datetime import timedelta
from pathlib import Path
from typing import Any

import environ

BASE_DIR = Path(__file__).resolve(strict=True).parent.parent
APPS_DIR = BASE_DIR / "apps"

env = environ.Env()

# Lê o arquivo .env automaticamente quando ele existir (silenciosamente
# ignorado se ausente — por exemplo, em produção, onde as variáveis vêm
# diretamente do ambiente do container).
env.read_env(str(BASE_DIR / ".env"))

DEBUG = env.bool("DJANGO_DEBUG", default=False)

# Detecta execução da suíte de testes para habilitar defaults seguros
# (SECRET_KEY, hosts) independente de DEBUG/.env.
RUNNING_TESTS = "pytest" in sys.modules or "test" in sys.argv

SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="django-insecure-change-me" if DEBUG or RUNNING_TESTS else None,
)
ALLOWED_HOSTS = env.list(
    "DJANGO_ALLOWED_HOSTS",
    default=(
        ["localhost", "127.0.0.1", "0.0.0.0"]  # noqa: S104
        if DEBUG or RUNNING_TESTS
        else []
    ),
)

TIME_ZONE = "America/Sao_Paulo"
LANGUAGE_CODE = "pt-br"
USE_I18N = True
USE_TZ = True

# Sem banco de dados relacional: o BFF não define DATABASES (Django usa o
# default global {}) — não há models, migrations nem ORM neste serviço.

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DJANGO_APPS = [
    "django.contrib.staticfiles",
]
THIRD_PARTY_APPS = [
    "rest_framework",
    "corsheaders",
    "drf_spectacular",
]
LOCAL_APPS = [
    "apps.core",
    "apps.zabbix",
    "apps.azure",
    "apps.sigpae",
    "apps.sgp",
    "apps.serap",
    "apps.sigescola",
    "apps.intranet",
    "apps.gipe",
    "apps.bensfisicos",
    "apps.sigla",
    "apps.limpeza",
    "apps.conectaformacao",
]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

if DEBUG:
    INSTALLED_APPS = ["whitenoise.runserver_nostatic", *INSTALLED_APPS]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        # APP_DIRS=True é necessário para o template HTML embutido do
        # SpectacularSwaggerView (drf-spectacular).
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
            ],
        },
    },
]

STATIC_ROOT = str(BASE_DIR / "staticfiles")
STATIC_URL = "/static/"
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Autenticação por API Key (padrão SME para microsserviços) — ver
# apps/core/authentication.py.
API_KEY = env("API_KEY", default="")
API_KEY_HEADER = env("API_KEY_HEADER", default="X-Api-Key")

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "apps.core.authentication.ApiKeyAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Sem django.contrib.auth (sem banco de dados): quando nenhuma
    # autenticação é resolvida, o DRF deixaria request.user como uma
    # instância de AnonymousUser por padrão, o que importaria
    # django.contrib.contenttypes (não instalado). None evita isso.
    "UNAUTHENTICATED_USER": None,
}

CORS_URLS_REGEX = r"^/api/.*$"
CORS_ALLOWED_ORIGINS = env.list(
    "DJANGO_CORS_ALLOWED_ORIGINS", default=["http://localhost:3000"]
)

SPECTACULAR_SETTINGS: dict[str, Any] = {
    "TITLE": "SME Autosservico BFF API",
    "DESCRIPTION": (
        "Documentação dos endpoints da API do SME Autosservico BFF: "
        "camada de orquestração e roteamento entre o frontend e as "
        "demais fontes de dados do autosserviço (backend, Azure DevOps, "
        "Zabbix, Grafana)."
    ),
    "VERSION": "1.0.0",
    # drf-spectacular não herda o DEFAULT_PERMISSION_CLASSES global do
    # DRF (SERVE_PERMISSIONS tem seu próprio default, AllowAny) — por
    # isso é preciso declarar explicitamente aqui. Fora de DEBUG, exige
    # a mesma API Key das demais rotas (não há login de admin, já que
    # este serviço não possui banco de dados/usuários). Em DEBUG, fica
    # aberto para permitir abrir o Swagger direto pelo navegador em
    # desenvolvimento local (uma navegação simples não consegue anexar
    # o header X-Api-Key). Em RUNNING_TESTS force-se a exigência da
    # chave independente do DEBUG do .env local, para os testes abaixo
    # não dependerem do ambiente de quem os executa. A authentication
    # class já é herdada corretamente do DEFAULT_AUTHENTICATION_CLASSES.
    "SERVE_PERMISSIONS": (
        ["rest_framework.permissions.AllowAny"]
        if DEBUG and not RUNNING_TESTS
        else ["rest_framework.permissions.IsAuthenticated"]
    ),
    "SCHEMA_PATH_PREFIX": "/api/v1/",
    "APPEND_COMPONENTS": {
        "securitySchemes": {
            "ApiKeyAuth": {
                "type": "apiKey",
                "in": "header",
                "name": API_KEY_HEADER,
            },
        },
    },
    "SECURITY": [{"ApiKeyAuth": []}],
}

# KeyDB (BFF_BROKER): broker do Celery e cache de estado da UI.
CELERY_BROKER_URL = env("CELERY_BROKER_URL", default="redis://keydb:6379/0")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default=CELERY_BROKER_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_TIME_LIMIT = 30

# Durante os testes usa cache em memória (rápido e isolado, sem exigir
# um KeyDB de verdade rodando). Fora dos testes, usa o KeyDB (BFF_BROKER).
CACHES: dict[str, dict[str, Any]]
if RUNNING_TESTS:
    CACHES = {
        "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": env("KEYDB_CACHE_URL", default="redis://keydb:6379/1"),
            "OPTIONS": {"CLIENT_CLASS": "django_redis.client.DefaultClient"},
        },
    }

# Zabbix (a camada de request nunca chama o Zabbix diretamente — só lê o
# cache; quem chama de verdade é uma Celery task, ver apps/zabbix/tasks.py).
ZABBIX_API_URL = env(
    "ZABBIX_API_URL", default="" if DEBUG or RUNNING_TESTS else None
)
ZABBIX_API_TOKEN = env(
    "ZABBIX_API_TOKEN", default="" if DEBUG or RUNNING_TESTS else None
)
ZABBIX_DEFAULT_HOST = env("ZABBIX_DEFAULT_HOST", default="Zabbix server")
ZABBIX_RECENT_WINDOW_MS = env.int(
    "ZABBIX_RECENT_WINDOW_MS", default=86_400_000
)
ZABBIX_HTTP_TIMEOUT = env.int("ZABBIX_HTTP_TIMEOUT", default=10)
ZABBIX_CACHE_TTL_STATUS_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_STATUS_SECONDS", default=60
)
ZABBIX_CACHE_TTL_JENKINS_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_JENKINS_SECONDS", default=90
)
ZABBIX_CACHE_TTL_DATABASE_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_DATABASE_SECONDS", default=180
)
ZABBIX_DATABASE_BEAT_INTERVAL_SECONDS = env.int(
    "ZABBIX_DATABASE_BEAT_INTERVAL_SECONDS", default=90
)
ZABBIX_LOCK_TTL_SECONDS = env.int("ZABBIX_LOCK_TTL_SECONDS", default=30)
# Controle de acessos do SGP: estado atual via beat, série do gráfico sob demanda.
ZABBIX_CONTROLE_ACESSOS_BEAT_INTERVAL_SECONDS = env.int(
    "ZABBIX_CONTROLE_ACESSOS_BEAT_INTERVAL_SECONDS", default=60
)
ZABBIX_CACHE_TTL_CONTROLE_ACESSOS_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_CONTROLE_ACESSOS_SECONDS", default=90
)
ZABBIX_CACHE_TTL_SERIE_ACESSOS_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_SERIE_ACESSOS_SECONDS", default=3600
)
ZABBIX_CACHE_TTL_SERIE_ACESSOS_HORA_SECONDS = env.int(
    "ZABBIX_CACHE_TTL_SERIE_ACESSOS_HORA_SECONDS", default=300
)

# Azure DevOps (mesma regra do Zabbix: a camada de request nunca chama o
# Azure diretamente — só lê o cache; quem chama é uma Celery task, ver
# apps/azure/tasks.py). Só o que varia por ambiente vem daqui; endpoint,
# timeout, TTLs e limites são constantes em apps/azure/constants.py.
AZURE_DEVOPS_PAT = env(
    "AZURE_DEVOPS_PAT", default="" if DEBUG or RUNNING_TESTS else None
)
AZURE_DEVOPS_ORGANIZATION = env("AZURE_DEVOPS_ORGANIZATION", default="")

# Kibana (infraestrutura genérica de leitura de métricas via proxy de
# busca do Kibana — ver apps/core/client_kibana.py). Ainda sem nenhum
# domínio de negócio consumindo isso; só o cliente está disponível.
KIBANA_URL = env("KIBANA_URL", default="" if DEBUG or RUNNING_TESTS else None)
KIBANA_USERNAME = env(
    "KIBANA_USERNAME", default="" if DEBUG or RUNNING_TESTS else None
)
KIBANA_PASSWORD = env(
    "KIBANA_PASSWORD", default="" if DEBUG or RUNNING_TESTS else None
)
KIBANA_HTTP_TIMEOUT = env.int("KIBANA_HTTP_TIMEOUT", default=10)

# SIGPAE (o BFF orquestra/cacheia as métricas servidas pelo backend do
# autosserviço — ver apps/sigpae/client.py). A chave de API é a esperada
# pelo backend no header ``API_KEY_HEADER``.
AUTOSSERVICO_BACKEND_URL = env(
    "AUTOSSERVICO_BACKEND_URL",
    default="" if DEBUG or RUNNING_TESTS else None,
)
AUTOSSERVICO_BACKEND_API_KEY = env(
    "AUTOSSERVICO_BACKEND_API_KEY",
    default="" if DEBUG or RUNNING_TESTS else None,
)
SIGPAE_CACHE_TTL_METRICAS_SECONDS = env.int(
    "SIGPAE_CACHE_TTL_METRICAS_SECONDS", default=300
)
SIGPAE_LOCK_TTL_SECONDS = env.int("SIGPAE_LOCK_TTL_SECONDS", default=30)
# Reaquece o cache das métricas em background antes de o TTL expirar, para
# a camada de request nunca encontrar cache frio (e devolver o fallback
# zerado). Deve ser menor que SIGPAE_CACHE_TTL_METRICAS_SECONDS.
SIGPAE_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "SIGPAE_METRICAS_BEAT_INTERVAL_SECONDS", default=240
)

# SGP (mesmo padrão do SIGPAE — o BFF orquestra/cacheia as métricas do
# backend, por ano letivo, segmento, semestre e bimestre). O beat mantém
# quente o período corrente; o intervalo deve ser menor que o TTL.
SGP_CACHE_TTL_METRICAS_SECONDS = env.int(
    "SGP_CACHE_TTL_METRICAS_SECONDS", default=3600
)
SGP_CACHE_TTL_PERIODOS_SECONDS = env.int(
    "SGP_CACHE_TTL_PERIODOS_SECONDS", default=6 * 3600
)
# Contrato com bloco faltando (backend degradado) fica só 1 min no cache.
SGP_CACHE_TTL_DEGRADADO_SECONDS = env.int(
    "SGP_CACHE_TTL_DEGRADADO_SECONDS", default=60
)
# O lock dura mais que a task (até 150s, ver apps/sgp/constants.py), para
# não disparar outra coleta enquanto a primeira ainda roda.
SGP_LOCK_TTL_SECONDS = env.int("SGP_LOCK_TTL_SECONDS", default=180)
SGP_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "SGP_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# SERAp (mesmo padrão do SGP — o BFF orquestra/cacheia as métricas do
# backend, por ano e bimestre). O beat mantém quente o período corrente;
# o intervalo deve ser menor que o TTL.
SERAP_CACHE_TTL_METRICAS_SECONDS = env.int(
    "SERAP_CACHE_TTL_METRICAS_SECONDS", default=3600
)
SERAP_LOCK_TTL_SECONDS = env.int("SERAP_LOCK_TTL_SECONDS", default=60)
SERAP_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "SERAP_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# SIG-Escola (mesmo padrão do SERAp — o BFF orquestra/cacheia as métricas
# do backend, pela combinação de filtros). O beat mantém quente só o
# cenário padrão (período corrente, rede toda); o intervalo deve ser menor
# que o TTL.
SIGESCOLA_CACHE_TTL_METRICAS_SECONDS = env.int(
    "SIGESCOLA_CACHE_TTL_METRICAS_SECONDS", default=3600
)
SIGESCOLA_LOCK_TTL_SECONDS = env.int("SIGESCOLA_LOCK_TTL_SECONDS", default=60)
SIGESCOLA_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "SIGESCOLA_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# Intranet. O intervalo do beat deve ser menor que o TTL.
INTRANET_CACHE_TTL_METRICAS_SECONDS = env.int(
    "INTRANET_CACHE_TTL_METRICAS_SECONDS", default=3600
)
INTRANET_LOCK_TTL_SECONDS = env.int("INTRANET_LOCK_TTL_SECONDS", default=60)
INTRANET_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "INTRANET_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# GIPE (mesmo padrão do SERAp, por ano letivo). O beat mantém quente o ano
# corrente; o intervalo deve ser menor que o TTL.
GIPE_CACHE_TTL_METRICAS_SECONDS = env.int(
    "GIPE_CACHE_TTL_METRICAS_SECONDS", default=3600
)
GIPE_LOCK_TTL_SECONDS = env.int("GIPE_LOCK_TTL_SECONDS", default=60)
GIPE_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "GIPE_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# Bens Físicos (mesmo padrão do SIGPAE, sem filtros). O beat mantém o cache
# quente; o intervalo deve ser menor que o TTL.
BENS_FISICOS_CACHE_TTL_METRICAS_SECONDS = env.int(
    "BENS_FISICOS_CACHE_TTL_METRICAS_SECONDS", default=3600
)
BENS_FISICOS_LOCK_TTL_SECONDS = env.int(
    "BENS_FISICOS_LOCK_TTL_SECONDS", default=60
)
BENS_FISICOS_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "BENS_FISICOS_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# SIGLA (mesmo padrão do Bens Físicos, sem filtros). O beat mantém o cache
# quente; o intervalo deve ser menor que o TTL.
SIGLA_CACHE_TTL_METRICAS_SECONDS = env.int(
    "SIGLA_CACHE_TTL_METRICAS_SECONDS", default=3600
)
SIGLA_LOCK_TTL_SECONDS = env.int("SIGLA_LOCK_TTL_SECONDS", default=60)
SIGLA_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "SIGLA_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# Limpeza (mesmo padrão do Bens Físicos, sem filtros). O beat mantém o cache
# quente; o intervalo deve ser menor que o TTL.
LIMPEZA_CACHE_TTL_METRICAS_SECONDS = env.int(
    "LIMPEZA_CACHE_TTL_METRICAS_SECONDS", default=3600
)
LIMPEZA_LOCK_TTL_SECONDS = env.int("LIMPEZA_LOCK_TTL_SECONDS", default=60)
LIMPEZA_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "LIMPEZA_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

# Conecta Formação (mesmo padrão do SIG-Escola, pela combinação de filtros).
# O beat mantém quente só o cenário padrão (mês corrente, todas as DREs); o
# intervalo deve ser menor que o TTL.
CONECTA_FORMACAO_CACHE_TTL_METRICAS_SECONDS = env.int(
    "CONECTA_FORMACAO_CACHE_TTL_METRICAS_SECONDS", default=3600
)
CONECTA_FORMACAO_LOCK_TTL_SECONDS = env.int(
    "CONECTA_FORMACAO_LOCK_TTL_SECONDS", default=60
)
CONECTA_FORMACAO_METRICAS_BEAT_INTERVAL_SECONDS = env.int(
    "CONECTA_FORMACAO_METRICAS_BEAT_INTERVAL_SECONDS", default=3300
)

CELERY_BEAT_SCHEDULE = {
    "zabbix-atualizar-status-bancos": {
        "task": "zabbix.atualizar_status_bancos",
        "schedule": timedelta(seconds=ZABBIX_DATABASE_BEAT_INTERVAL_SECONDS),
    },
    "zabbix-atualizar-controle-acessos": {
        "task": "zabbix.atualizar_controle_acessos",
        "schedule": timedelta(
            seconds=ZABBIX_CONTROLE_ACESSOS_BEAT_INTERVAL_SECONDS
        ),
    },
    "sigpae-atualizar-metricas": {
        "task": "sigpae.atualizar_metricas",
        "schedule": timedelta(seconds=SIGPAE_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "sgp-aquecer-periodo-corrente": {
        "task": "sgp.aquecer_periodo_corrente",
        "schedule": timedelta(seconds=SGP_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "serap-aquecer-periodo-corrente": {
        "task": "serap.aquecer_periodo_corrente",
        "schedule": timedelta(seconds=SERAP_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "sigescola-aquecer-padrao": {
        "task": "sigescola.aquecer_padrao",
        "schedule": timedelta(
            seconds=SIGESCOLA_METRICAS_BEAT_INTERVAL_SECONDS
        ),
    },
    "intranet-aquecer-periodos": {
        "task": "intranet.aquecer_periodos",
        "schedule": timedelta(seconds=INTRANET_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "gipe-aquecer-ano-corrente": {
        "task": "gipe.aquecer_ano_corrente",
        "schedule": timedelta(seconds=GIPE_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "bensfisicos-atualizar-metricas": {
        "task": "bensfisicos.atualizar_metricas",
        "schedule": timedelta(
            seconds=BENS_FISICOS_METRICAS_BEAT_INTERVAL_SECONDS
        ),
    },
    "sigla-atualizar-metricas": {
        "task": "sigla.atualizar_metricas",
        "schedule": timedelta(seconds=SIGLA_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "limpeza-atualizar-metricas": {
        "task": "limpeza.atualizar_metricas",
        "schedule": timedelta(seconds=LIMPEZA_METRICAS_BEAT_INTERVAL_SECONDS),
    },
    "conectaformacao-aquecer-padrao": {
        "task": "conectaformacao.aquecer_padrao",
        "schedule": timedelta(
            seconds=CONECTA_FORMACAO_METRICAS_BEAT_INTERVAL_SECONDS
        ),
    },
}

if not DEBUG and not RUNNING_TESTS:
    CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])
    SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=518400)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool(
        "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", default=True
    )
    SECURE_HSTS_PRELOAD = env.bool("DJANGO_SECURE_HSTS_PRELOAD", default=True)
    SECURE_CONTENT_TYPE_NOSNIFF = True
