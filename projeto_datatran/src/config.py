"""Configuração da aplicação: variáveis de ambiente, arquivo .env e st.secrets.

Ordem de prioridade: variável de ambiente > arquivo .env > .streamlit/secrets.toml ([mysql]).
Nenhuma senha fica escrita no código.
"""
from __future__ import annotations

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMINHO_CSV_PRATA = RAIZ / "dados" / "prata" / "datatran2016_tratada.csv"
PASTA_BRONZE = RAIZ / "dados" / "bronze"
PASTA_OURO = RAIZ / "dados" / "ouro"
ARQUIVO_GEOJSON = RAIZ / "assets" / "geojson" / "brasil_uf.geojson"


def _ler_dotenv() -> dict[str, str]:
    caminho = RAIZ / ".env"
    valores: dict[str, str] = {}
    if not caminho.exists():
        return valores
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.partition("=")
        valores[chave.strip()] = valor.strip().strip('"').strip("'")
    return valores


def _segredo_streamlit(chave: str) -> str | None:
    """Lê [mysql] de .streamlit/secrets.toml (host, port, user, password, database, table, query)."""
    try:
        import streamlit as st

        secao = st.secrets.get("mysql", {})
        valor = secao.get(chave)
        return None if valor is None else str(valor)
    except Exception:  # sem secrets.toml, fora do Streamlit etc.
        return None


def obter(chave_env: str, chave_secret: str, padrao: str | None = None) -> str | None:
    if os.environ.get(chave_env):
        return os.environ[chave_env]
    dotenv = _ler_dotenv()
    if dotenv.get(chave_env):
        return dotenv[chave_env]
    return _segredo_streamlit(chave_secret) or padrao


def obter_config_db() -> dict:
    return {
        "host": obter("DB_HOST", "host"),
        "port": int(obter("DB_PORT", "port", "3306")),
        "user": obter("DB_USER", "user"),
        "password": obter("DB_PASSWORD", "password", ""),
        "database": obter("DB_NAME", "database"),
        "tabela": obter("DB_TABLE", "table", "acidentes"),
        "query": obter("DB_QUERY", "query"),
        "fonte": (obter("DATA_SOURCE", "source", "auto") or "auto").lower(),
    }


def db_configurado(cfg: dict) -> bool:
    return bool(cfg.get("host") and cfg.get("user") and cfg.get("database"))
