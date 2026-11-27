"""Gráficos Plotly com identidade visual única. Cinza = categorias genéricas (limitação)."""
from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go

from .utils import CATEGORIAS_GENERICAS, CORES, fmt_dec

FONTE = "Segoe UI, Inter, Arial, sans-serif"


def _base(fig: go.Figure, titulo: str | None, altura: int) -> go.Figure:
    fig.update_layout(
        template="plotly_white", height=altura, separators=",.",
        title=dict(text=titulo, x=0, xanchor="left", font=dict(size=16, color=CORES["principal"])) if titulo else None,
        margin=dict(l=10, r=20, t=50 if titulo else 20, b=10),
        font=dict(family=FONTE, size=12, color="#1B2430"),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0),
        hoverlabel=dict(font_size=12),
    )
    return fig


def barras_h(tab, categoria, valor, titulo=None, rotulo_valor=None, casas=0, cor=None, limite=None,
             altura=None):
    t = tab.head(limite) if limite else tab
    cores = [CORES["neutro"] if str(c) in CATEGORIAS_GENERICAS else (cor or CORES["principal"]) for c in t[categoria]]
    fig = go.Figure(go.Bar(
        x=t[valor], y=t[categoria].astype(str), orientation="h", marker_color=cores,
        text=[fmt_dec(v, casas) for v in t[valor]], textposition="outside", cliponaxis=False,
        hovertemplate=f"<b>%{{y}}</b><br>{rotulo_valor or valor}: %{{x:,.{casas}f}}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", title=None)
    fig.update_xaxes(title=rotulo_valor, showgrid=True, gridcolor="#EEF2F7")
    return _base(fig, titulo, altura or max(260, 30 * len(t) + 90))


def colunas(tab, x, valor, titulo=None, rotulo_valor=None, casas=0, cor=None, altura=340):
    fig = go.Figure(go.Bar(
        x=tab[x].astype(str), y=tab[valor], marker_color=cor or CORES["principal"],
        text=[fmt_dec(v, casas) for v in tab[valor]], textposition="outside", cliponaxis=False,
        hovertemplate=f"<b>%{{x}}</b><br>{rotulo_valor or valor}: %{{y:,.{casas}f}}<extra></extra>"))
    fig.update_xaxes(title=None, type="category")
    fig.update_yaxes(title=rotulo_valor, gridcolor="#EEF2F7")
    return _base(fig, titulo, altura)


def linha(tab, x, series, titulo=None, altura=340):
    """series: lista de (coluna, nome, cor)."""
    fig = go.Figure()
    for coluna, nome, cor in series:
        fig.add_trace(go.Scatter(x=tab[x].astype(str), y=tab[coluna], name=nome, mode="lines+markers",
                                 line=dict(color=cor, width=3), marker=dict(size=7),
                                 hovertemplate=f"<b>%{{x}}</b><br>{nome}: %{{y:,.0f}}<extra></extra>"))
    fig.update_xaxes(title=None, type="category")
    fig.update_yaxes(gridcolor="#EEF2F7", rangemode="tozero")
    return _base(fig, titulo, altura)


def barras_agrupadas(tab, x, series, titulo=None, altura=360):
    fig = go.Figure()
    for coluna, nome, cor in series:
        fig.add_trace(go.Bar(x=tab[x].astype(str), y=tab[coluna], name=nome, marker_color=cor,
                             hovertemplate=f"<b>%{{x}}</b><br>{nome}: %{{y:,.1f}}<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title=None, type="category")
    fig.update_yaxes(gridcolor="#EEF2F7")
    return _base(fig, titulo, altura)


def heatmap(pivot, titulo=None, rotulo="Acidentes", altura=360, escala=None):
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[f"{int(c):02d}h" for c in pivot.columns], y=list(pivot.index),
        colorscale=escala or [[0, "#F1F7FD"], [0.5, "#4FA3E0"], [1, "#0B2545"]],
        colorbar=dict(title=rotulo), xgap=2, ygap=2,
        hovertemplate="%{y} · %{x}<br>" + rotulo + ": %{z:,.0f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return _base(fig, titulo, altura)


def heatmap_cruzamento(pivot, titulo=None, rotulo="", altura=420, casas=1):
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[str(c) for c in pivot.columns], y=[str(i) for i in pivot.index],
        colorscale=[[0, "#FFF5F5"], [1, CORES["grave"]]], colorbar=dict(title=rotulo), xgap=2, ygap=2,
        text=[[fmt_dec(v, casas) if v == v else "" for v in linha_] for linha_ in pivot.values],
        texttemplate="%{text}", hovertemplate="%{y} × %{x}<br>" + rotulo + ": %{z:,.1f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return _base(fig, titulo, altura)


def dispersao(tab, x, y, rotulo, tamanho="mortos", titulo=None, xlabel=None, ylabel=None, altura=440):
    """Frequência (x) × gravidade (y). Linhas tracejadas = medianas: delimitam os quadrantes."""
    fig = px.scatter(tab, x=x, y=y, size=tamanho, hover_name=rotulo, size_max=38,
                     color_discrete_sequence=[CORES["principal"]])
    fig.update_traces(marker=dict(opacity=0.75, line=dict(width=1, color="white")),
                      hovertemplate="<b>%{hovertext}</b><br>" + (xlabel or x) + ": %{x:,.0f}<br>"
                      + (ylabel or y) + ": %{y:,.1f}<extra></extra>")
    fig.add_vline(x=float(tab[x].median()), line_dash="dash", line_color=CORES["neutro"])
    fig.add_hline(y=float(tab[y].median()), line_dash="dash", line_color=CORES["neutro"])
    fig.update_xaxes(title=xlabel or x, gridcolor="#EEF2F7")
    fig.update_yaxes(title=ylabel or y, gridcolor="#EEF2F7")
    return _base(fig, titulo, altura)
