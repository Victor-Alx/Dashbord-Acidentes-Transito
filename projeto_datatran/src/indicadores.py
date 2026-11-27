"""Regras de negócio centralizadas: todos os dashboards calculam os indicadores AQUI.

Convenções:
- "acidente" = uma linha da base (uma ocorrência registrada pela PRF).
- "vítimas" = mortos + feridos. "pessoas envolvidas" inclui ilesos e ignorados.
- "acidente fatal" = acidente com pelo menos 1 morto (coincide 100% com a classificação
  "Com Vítimas Fatais" na base de 2016, verificado na análise exploratória).
- Não há dados de fluxo de veículos: nenhum indicador aqui é "taxa de risco de trânsito".
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Pesos do índice de severidade (decisão do grupo, documentada; ajuste aqui se necessário).
PESO_MORTO = 13
PESO_GRAVE = 4
PESO_LEVE = 1

NIVEL_ALTA = "🔴 Alta prioridade"
NIVEL_ATENCAO = "🟡 Atenção"
NIVEL_MONITORAR = "🔵 Monitorar"

METRICAS = {
    "Acidentes": "acidentes",
    "Mortos": "mortos",
    "Acidentes fatais": "acidentes_fatais",
    "Mortos por 100 acidentes": "mortos_100",
    "% de acidentes fatais": "pct_fatais",
    "Feridos graves por 100 acidentes": "graves_100",
    "Severidade média (pontos por acidente)": "severidade_media",
}
METRICAS_CASAS = {"acidentes": 0, "mortos": 0, "acidentes_fatais": 0, "mortos_100": 1,
                  "pct_fatais": 1, "graves_100": 1, "severidade_media": 2}

COLUNAS_AGREGADAS = ["acidentes", "mortos", "feridos_graves", "feridos_leves", "feridos", "pessoas",
                     "veiculos", "acidentes_fatais", "pontos", "pct_fatais", "mortos_100",
                     "graves_100", "severidade_media"]


# ------------------------------------------------------------------ derivadas
def adicionar_derivadas_severidade(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["acidente_fatal"] = (df["mortos"] > 0).astype(int)
    df["pontos_severidade"] = (PESO_MORTO * df["mortos"] + PESO_GRAVE * df["feridos_graves"]
                               + PESO_LEVE * df["feridos_leves"])
    return df


def _div(a, b, mult: float = 1.0):
    return float(a) / float(b) * mult if b else 0.0


# ------------------------------------------------------------------ KPIs
def calcular_kpis(df: pd.DataFrame) -> dict:
    """Os 13 KPIs do projeto. Sempre recalculados sobre o DataFrame recebido (já filtrado)."""
    n = int(len(df))
    if n == 0:
        return {"acidentes": 0, "mortos": 0, "feridos": 0, "feridos_graves": 0, "feridos_leves": 0,
                "pessoas": 0, "veiculos": 0, "acidentes_fatais": 0, "pct_fatais": 0.0,
                "mortos_100": 0.0, "graves_100": 0.0, "principal_causa": None,
                "principal_causa_especifica": None, "uf_top": None, "uf_top_acidentes": 0}
    causas = df.groupby("causa_acidente").size().sort_values(ascending=False)
    especificas = causas.drop(labels=["Outras", "Não informado"], errors="ignore")
    ufs = df.groupby("uf").size().sort_values(ascending=False)
    fatais = int(df["acidente_fatal"].sum())
    mortos = int(df["mortos"].sum())
    graves = int(df["feridos_graves"].sum())
    return {
        "acidentes": n,
        "mortos": mortos,
        "feridos": int(df["feridos"].sum()),
        "feridos_graves": graves,
        "feridos_leves": int(df["feridos_leves"].sum()),
        "pessoas": int(df["pessoas"].sum()),
        "veiculos": int(df["veiculos"].sum()),
        "acidentes_fatais": fatais,
        "pct_fatais": _div(fatais, n, 100),
        "mortos_100": _div(mortos, n, 100),
        "graves_100": _div(graves, n, 100),
        "principal_causa": causas.index[0],
        "principal_causa_especifica": especificas.index[0] if len(especificas) else None,
        "uf_top": ufs.index[0],
        "uf_top_acidentes": int(ufs.iloc[0]),
    }


# ------------------------------------------------------------------ agregações
def agrupar(df: pd.DataFrame, por, ordenar_por: str = "acidentes") -> pd.DataFrame:
    """Agrega acidentes/vítimas e indicadores proporcionais por uma ou mais colunas."""
    por = [por] if isinstance(por, str) else list(por)
    if df.empty:
        return pd.DataFrame(columns=por + COLUNAS_AGREGADAS)
    g = (df.groupby(por, observed=True, dropna=False)
           .agg(acidentes=("id", "size"), mortos=("mortos", "sum"),
                feridos_graves=("feridos_graves", "sum"), feridos_leves=("feridos_leves", "sum"),
                feridos=("feridos", "sum"), pessoas=("pessoas", "sum"), veiculos=("veiculos", "sum"),
                acidentes_fatais=("acidente_fatal", "sum"), pontos=("pontos_severidade", "sum"))
           .reset_index())
    g["pct_fatais"] = g["acidentes_fatais"] / g["acidentes"] * 100
    g["mortos_100"] = g["mortos"] / g["acidentes"] * 100
    g["graves_100"] = g["feridos_graves"] / g["acidentes"] * 100
    g["severidade_media"] = g["pontos"] / g["acidentes"]
    return g.sort_values(ordenar_por, ascending=False).reset_index(drop=True)


def classificar_atencao(pontos: pd.Series) -> pd.Series:
    """Critério transparente: relativo ao conjunto exibido.
    P90 ou mais -> Alta prioridade; P75 a P90 -> Atenção; abaixo -> Monitorar.
    Com menos de 4 itens não há distribuição para comparar: tudo 'Monitorar'."""
    if len(pontos) < 4:
        return pd.Series([NIVEL_MONITORAR] * len(pontos), index=pontos.index)
    p90, p75 = pontos.quantile([0.90, 0.75])
    return pd.Series(np.select([pontos >= p90, pontos >= p75], [NIVEL_ALTA, NIVEL_ATENCAO],
                               default=NIVEL_MONITORAR), index=pontos.index)


def com_prioridade(tab: pd.DataFrame, coluna_pontos: str = "pontos") -> pd.DataFrame:
    tab = tab.copy()
    if not tab.empty:
        tab["prioridade"] = classificar_atencao(tab[coluna_pontos])
    else:
        tab["prioridade"] = pd.Series(dtype=str)
    return tab


def serie_mensal(df: pd.DataFrame) -> pd.DataFrame:
    base = pd.DataFrame({"mes": range(1, 13)})
    if df.empty:
        tab = base.assign(acidentes=0, mortos=0, acidentes_fatais=0)
    else:
        g = agrupar(df, "mes", ordenar_por="mes")[["mes", "acidentes", "mortos", "acidentes_fatais"]]
        g["mes"] = g["mes"].astype(int)
        tab = base.merge(g, on="mes", how="left").fillna(0)
    from .utils import MESES
    tab["mes_nome"] = tab["mes"].map(dict(enumerate(MESES, 1)))
    return tab


def serie_hora(df: pd.DataFrame) -> pd.DataFrame:
    base = pd.DataFrame({"hora": range(24)})
    if df.empty:
        return base.assign(acidentes=0, mortos=0, mortos_100=0.0)
    g = agrupar(df.dropna(subset=["hora"]).assign(hora=lambda d: d["hora"].astype(int)), "hora",
                ordenar_por="hora")[["hora", "acidentes", "mortos", "mortos_100"]]
    return base.merge(g, on="hora", how="left").fillna(0)


def matriz_hora_dia(df: pd.DataFrame, valor: str = "acidentes") -> pd.DataFrame:
    from .utils import DIAS_SEMANA
    horas = list(range(24))
    if df.empty:
        return pd.DataFrame(0, index=DIAS_SEMANA, columns=horas)
    d = df.dropna(subset=["hora"]).assign(hora=lambda x: x["hora"].astype(int))
    if valor == "mortos":
        piv = d.pivot_table(index="dia_semana", columns="hora", values="mortos", aggfunc="sum")
    else:
        piv = d.pivot_table(index="dia_semana", columns="hora", values="id", aggfunc="size")
    return piv.reindex(index=DIAS_SEMANA, columns=horas).fillna(0)


def media_diaria_por_tipo_dia(df: pd.DataFrame, ano: int = 2016) -> pd.DataFrame:
    """Dia útil x fim de semana: compara MÉDIA DIÁRIA (acidentes / nº de dias do tipo),
    pois há 5 dias úteis para 2 de fim de semana. Considera os meses com ocorrências na seleção."""
    if df.empty:
        return pd.DataFrame({"tipo_dia": ["Dia útil", "Final de semana"], "acidentes": 0,
                             "dias": 0, "media_diaria": 0.0, "mortos": 0})
    meses = set(df["mes"].dropna().astype(int))
    cal = pd.DataFrame({"data": pd.date_range(f"{ano}-01-01", f"{ano}-12-31")})
    cal = cal[cal["data"].dt.month.isin(meses)]
    cal["tipo_dia"] = np.where(cal["data"].dt.dayofweek >= 5, "Final de semana", "Dia útil")
    dias = cal.groupby("tipo_dia").size().rename("dias")
    g = df.groupby("tipo_dia").agg(acidentes=("id", "size"), mortos=("mortos", "sum"))
    out = g.join(dias).reset_index()
    out["media_diaria"] = out["acidentes"] / out["dias"]
    return out


def trechos_criticos(df: pd.DataFrame, janela_km: int = 10, min_acidentes: int = 20) -> pd.DataFrame:
    """Janelas de km em cada rodovia/UF com concentração histórica de acidentes e severidade."""
    d = df.dropna(subset=["km"])
    if d.empty:
        return pd.DataFrame()
    d = d.assign(km_ini=(d["km"] // janela_km * janela_km).astype(int))
    g = agrupar(d, ["rodovia_uf", "km_ini"], ordenar_por="pontos")
    g = g[g["acidentes"] >= min_acidentes].copy()
    if g.empty:
        return g
    g["trecho"] = (g["rodovia_uf"] + " · km " + g["km_ini"].astype(str) + "–"
                   + (g["km_ini"] + janela_km).astype(str))
    return com_prioridade(g)


def participacao(df: pd.DataFrame, mascara: pd.Series) -> dict:
    """% dos acidentes e % dos mortos que cabem em um recorte (para mostrar concentração)."""
    if df.empty:
        return {"pct_acidentes": 0.0, "pct_mortos": 0.0}
    return {"pct_acidentes": float(mascara.mean() * 100),
            "pct_mortos": _div(df.loc[mascara, "mortos"].sum(), df["mortos"].sum(), 100)}


# ------------------------------------------------------------------ dicionário de indicadores
_FONTE = "datatran2016_tratada (MySQL ou CSV)"
DICIONARIO_INDICADORES = [
    {"Nome": "Total de acidentes", "Definição": "Ocorrências registradas pela PRF.", "Fórmula": "contagem de linhas", "Fonte": _FONTE, "Unidade": "acidentes", "Finalidade": "Dimensionar o problema.", "Limitações": "Não considera fluxo de veículos: não é taxa de risco."},
    {"Nome": "Total de mortos", "Definição": "Soma de óbitos registrados nos acidentes.", "Fórmula": "Σ mortos", "Fonte": _FONTE, "Unidade": "pessoas", "Finalidade": "Medir o impacto humano.", "Limitações": "Óbitos após o atendimento/no hospital podem não constar."},
    {"Nome": "Total de feridos", "Definição": "Feridos leves + feridos graves.", "Fórmula": "Σ feridos", "Fonte": _FONTE, "Unidade": "pessoas", "Finalidade": "Medir vítimas não fatais.", "Limitações": "Classificação leve/grave feita no registro."},
    {"Nome": "Total de feridos graves", "Definição": "Feridos com lesões graves.", "Fórmula": "Σ feridos_graves", "Fonte": _FONTE, "Unidade": "pessoas", "Finalidade": "Priorizar prevenção de casos graves.", "Limitações": "Critério de 'grave' depende do registro policial."},
    {"Nome": "Total de feridos leves", "Definição": "Feridos com lesões leves.", "Fórmula": "Σ feridos_leves", "Fonte": _FONTE, "Unidade": "pessoas", "Finalidade": "Completar o quadro de vítimas.", "Limitações": "Mesmas do indicador anterior."},
    {"Nome": "Pessoas envolvidas", "Definição": "Todas as pessoas nos acidentes (mortos, feridos, ilesos, ignorados).", "Fórmula": "Σ pessoas", "Fonte": _FONTE, "Unidade": "pessoas", "Finalidade": "Diferenciar envolvidos de vítimas.", "Limitações": "Envolvidas ≠ vítimas."},
    {"Nome": "Veículos envolvidos", "Definição": "Soma de veículos nos acidentes.", "Fórmula": "Σ veiculos", "Fonte": _FONTE, "Unidade": "veículos", "Finalidade": "Dimensionar a complexidade das ocorrências.", "Limitações": "Valores extremos sinalizados (alerta_veiculos_extremos)."},
    {"Nome": "Acidentes fatais", "Definição": "Acidentes com ao menos 1 morto.", "Fórmula": "contagem de linhas com mortos > 0", "Fonte": _FONTE, "Unidade": "acidentes", "Finalidade": "Focar nos desfechos mais graves.", "Limitações": "Igual a 'Com Vítimas Fatais' em 2016."},
    {"Nome": "% de acidentes fatais", "Definição": "Parcela dos acidentes que tiveram morte.", "Fórmula": "acidentes fatais ÷ acidentes × 100", "Fonte": _FONTE, "Unidade": "%", "Finalidade": "Comparar gravidade entre recortes de tamanhos diferentes.", "Limitações": "Amostras pequenas oscilam muito; usamos mínimo de acidentes nos rankings."},
    {"Nome": "Mortos por 100 acidentes", "Definição": "Letalidade média por acidente.", "Fórmula": "mortos ÷ acidentes × 100", "Fonte": _FONTE, "Unidade": "mortos/100 acidentes", "Finalidade": "Separar frequência de gravidade.", "Limitações": "Não é mortes por habitante nem por veículo-km."},
    {"Nome": "Feridos graves por 100 acidentes", "Definição": "Gravidade não fatal média.", "Fórmula": "feridos graves ÷ acidentes × 100", "Fonte": _FONTE, "Unidade": "graves/100 acidentes", "Finalidade": "Complementar a letalidade.", "Limitações": "Mesmas do indicador de feridos graves."},
    {"Nome": "Severidade (pontos)", "Definição": f"Pontuação ponderada: {PESO_MORTO}×mortos + {PESO_GRAVE}×graves + {PESO_LEVE}×leves.", "Fórmula": "Σ pontos; média = pontos ÷ acidentes", "Fonte": _FONTE, "Unidade": "pontos", "Finalidade": "Ordenar rodovias, municípios e trechos por gravidade acumulada.", "Limitações": "Pesos são escolha do grupo (inspirada na lógica de UPS), não norma oficial."},
    {"Nome": "Nível de prioridade", "Definição": "Alta (≥P90), Atenção (P75–P90), Monitorar (<P75) da severidade (pontos) dentro da lista exibida.", "Fórmula": "percentis de pontos", "Fonte": _FONTE, "Unidade": "categoria", "Finalidade": "Apontar onde investigar primeiro.", "Limitações": "Critério relativo: muda com os filtros; indica onde investigar, não prova causa."},
    {"Nome": "Principal causa registrada", "Definição": "Causa com mais acidentes (também mostrada sem 'Outras').", "Fórmula": "moda de causa_acidente", "Fonte": _FONTE, "Unidade": "categoria", "Finalidade": "Direcionar campanhas.", "Limitações": "'Outras' é genérica e concentra ~26% dos registros."},
    {"Nome": "Estado com mais ocorrências", "Definição": "UF com maior contagem de acidentes.", "Fórmula": "moda de uf", "Fonte": _FONTE, "Unidade": "UF", "Finalidade": "Localizar o maior volume.", "Limitações": "Volume reflete também tamanho da malha e tráfego."},
]
