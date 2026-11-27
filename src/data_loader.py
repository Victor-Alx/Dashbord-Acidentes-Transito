"""Carga dos dados: MySQL (preferencial) ou CSV tratado (fallback), com normalização única."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import config
from .indicadores import adicionar_derivadas_severidade
from .utils import MESES, REGIAO_POR_UF

COLUNAS_OBRIGATORIAS = [
    "id", "data_inversa", "dia_semana", "horario", "uf", "br", "km", "municipio", "causa_acidente",
    "tipo_acidente", "classificacao_acidente", "fase_dia", "sentido_via", "condicao_metereologica",
    "tipo_pista", "tracado_via", "uso_solo", "pessoas", "mortos", "feridos_leves", "feridos_graves",
    "ilesos", "ignorados", "feridos", "veiculos",
]
COLUNAS_NUMERICAS = ["br", "km", "pessoas", "mortos", "feridos_leves", "feridos_graves", "ilesos",
                     "ignorados", "feridos", "veiculos"]
COLUNAS_CATEGORICAS = ["dia_semana", "uf", "municipio", "causa_acidente", "tipo_acidente",
                       "classificacao_acidente", "fase_dia", "sentido_via", "condicao_metereologica",
                       "tipo_pista", "tracado_via", "uso_solo"]
ALIASES = {"condicao_meteorologica": "condicao_metereologica", "data": "data_inversa",
           "hora": "horario", "causa": "causa_acidente", "tipo": "tipo_acidente"}


# ------------------------------------------------------------------ leitura
def ler_csv(caminho: Path | str = config.CAMINHO_CSV_PRATA) -> pd.DataFrame:
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(
            f"CSV tratado não encontrado em {caminho}. Coloque 'datatran2016_tratada.csv' em dados/prata/.")
    return pd.read_csv(caminho, sep=";", encoding="utf-8-sig", low_memory=False)


def _nome_sql_seguro(nome: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)?", nome or ""):
        raise ValueError(f"Nome de tabela inválido: {nome!r}")
    return ".".join(f"`{p}`" for p in nome.split("."))


def criar_engine(cfg: dict, com_banco: bool = True):
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL

    url = URL.create("mysql+pymysql", username=cfg["user"], password=cfg.get("password") or None,
                     host=cfg["host"], port=cfg["port"],
                     database=cfg["database"] if com_banco else None, query={"charset": "utf8mb4"})
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 8})


def ler_mysql(cfg: dict) -> pd.DataFrame:
    from sqlalchemy import text

    sql = cfg.get("query") or f"SELECT * FROM {_nome_sql_seguro(cfg['tabela'])}"
    engine = criar_engine(cfg)
    try:
        with engine.connect() as con:
            return pd.read_sql(text(sql), con)
    finally:
        engine.dispose()


# ------------------------------------------------------------------ normalização
def _extrair_hora(serie: pd.Series) -> pd.Series:
    if pd.api.types.is_timedelta64_dtype(serie):  # TIME do MySQL chega como timedelta
        return serie.dt.components.hours.astype("float")
    return pd.to_numeric(serie.astype(str).str.extract(r"^\s*(\d{1,2}):")[0], errors="coerce")


def _horario_texto(serie: pd.Series) -> pd.Series:
    if pd.api.types.is_timedelta64_dtype(serie):
        c = serie.dt.components
        return (c.hours.astype(str).str.zfill(2) + ":" + c.minutes.astype(str).str.zfill(2) + ":"
                + c.seconds.astype(str).str.zfill(2)).where(serie.notna())
    return serie.astype(str).where(serie.notna())


def normalizar(df: pd.DataFrame) -> pd.DataFrame:
    """Padroniza nomes/tipos e cria as colunas derivadas usadas por todas as páginas."""
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.rename(columns={a: o for a, o in ALIASES.items() if a in df.columns and o not in df.columns})
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise ValueError("Colunas ausentes nos dados: " + ", ".join(faltando)
                         + ". Veja documentacao/dicionario_dados.md.")

    for c in COLUNAS_NUMERICAS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["pessoas", "mortos", "feridos_leves", "feridos_graves", "ilesos", "ignorados",
              "feridos", "veiculos"]:
        df[c] = df[c].fillna(0).astype(int)
    df["id"] = pd.to_numeric(df["id"], errors="coerce")

    for c in COLUNAS_CATEGORICAS:
        df[c] = df[c].astype("string").str.strip().replace("", pd.NA).fillna("Não informado").astype(str)
    df["uf"] = df["uf"].str.upper()

    df["data"] = pd.to_datetime(df["data_inversa"], errors="coerce")
    df["mes"] = df["data"].dt.month
    df["mes_nome"] = df["mes"].map(dict(enumerate(MESES, 1))).fillna("Não informado")
    df["hora"] = _extrair_hora(df["horario"])
    df["horario"] = _horario_texto(df["horario"])
    df["tipo_dia"] = np.where(df["dia_semana"].isin(["Sábado", "Domingo"]), "Final de semana", "Dia útil")
    df["regiao"] = df["uf"].map(REGIAO_POR_UF).fillna("Não informada")

    br_int = df["br"].round().astype("Int64")
    df["rodovia"] = ("BR-" + br_int.astype(str).str.zfill(3)).where(br_int.notna(), "Não informada")
    df["rodovia_uf"] = df["rodovia"] + " · " + df["uf"]
    df["municipio_uf"] = df["municipio"] + " / " + df["uf"]
    return adicionar_derivadas_severidade(df)


# ------------------------------------------------------------------ carga com fallback
def carregar_dados(fonte: str = "auto") -> tuple[pd.DataFrame, dict]:
    """fonte: 'auto' (MySQL e, se falhar, CSV) | 'mysql' | 'csv'. Devolve (df, metadados)."""
    cfg = config.obter_config_db()
    fonte = (fonte or cfg["fonte"]).lower()
    aviso, bruto, origem = None, None, None

    if fonte in ("auto", "mysql"):
        if config.db_configurado(cfg):
            try:
                bruto = ler_mysql(cfg)
                origem = f"MySQL · {cfg['database']}." + ("consulta personalizada" if cfg["query"] else cfg["tabela"])
            except Exception as exc:  # qualquer falha de conexão/consulta
                if fonte == "mysql":
                    raise RuntimeError(f"Falha ao ler o MySQL: {exc}") from exc
                aviso = f"MySQL indisponível ({type(exc).__name__}); usando o CSV tratado local."
        elif fonte == "mysql":
            raise RuntimeError("MySQL não configurado. Defina DB_HOST, DB_USER, DB_NAME (.env ou secrets).")
        else:
            aviso = "MySQL não configurado; usando o CSV tratado local."

    if bruto is None:
        bruto = ler_csv()
        origem = f"CSV tratado · {config.CAMINHO_CSV_PRATA.name}"

    df = normalizar(bruto)
    ini, fim = df["data"].min(), df["data"].max()
    meta = {
        "fonte": origem, "aviso": aviso, "registros": int(len(df)),
        "periodo": f"{ini:%d/%m/%Y} a {fim:%d/%m/%Y}" if pd.notna(ini) else "indisponível",
        "periodo_dias": int((fim - ini).days + 1) if pd.notna(ini) else 0,
        "atualizado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "origem_dado": "Polícia Rodoviária Federal (PRF) — acidentes em rodovias federais, 2016",
    }
    return df, meta


try:  # cache só quando rodando dentro do Streamlit
    import streamlit as st

    @st.cache_data(show_spinner="Carregando e preparando os dados…")
    def carregar_dados_cache(fonte: str = "auto"):
        return carregar_dados(fonte)
except Exception:  # testes sem Streamlit
    def carregar_dados_cache(fonte: str = "auto"):
        return carregar_dados(fonte)
