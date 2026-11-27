"""Mapas por UF. Base do projeto não tem latitude/longitude: usamos agregação por UF.
- Preferencial: mapa coroplético com malha oficial do IBGE (assets/geojson/brasil_uf.geojson).
- Fallback (sem arquivo/Internet): mapa em grade (cartograma), sem inventar coordenadas."""
from __future__ import annotations

import json
import urllib.request

import plotly.express as px

from . import config
from .utils import CORES, NOME_UF, REGIAO_POR_UF

COD_IBGE_UF = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
               "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
               "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP", "41": "PR",
               "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}
URL_IBGE = ("https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
            "?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=UF")

# posição (coluna, linha) de cada UF no cartograma em grade
GRADE = {"RR": (3, 0), "AP": (5, 0), "AM": (2, 1), "PA": (4, 1), "MA": (5, 1), "CE": (6, 1), "RN": (7, 1),
         "AC": (1, 2), "RO": (2, 2), "TO": (4, 2), "PI": (5, 2), "PE": (6, 2), "PB": (7, 2),
         "MT": (3, 3), "GO": (4, 3), "BA": (5, 3), "AL": (6, 3), "MS": (3, 4), "DF": (4, 4),
         "MG": (5, 4), "SE": (6, 4), "SP": (4, 5), "RJ": (5, 5), "ES": (6, 5), "PR": (4, 6),
         "SC": (4, 7), "RS": (4, 8)}

_cache_geojson: dict | None = None


def _sigla_da_feature(props: dict) -> str | None:
    for v in props.values():
        if isinstance(v, str) and v.upper() in NOME_UF:
            return v.upper()
    for v in props.values():
        if str(v) in COD_IBGE_UF:
            return COD_IBGE_UF[str(v)]
    return None


def _preparar(gj: dict) -> dict | None:
    for feat in gj.get("features", []):
        sigla = _sigla_da_feature(feat.get("properties", {}))
        feat["properties"]["sigla"] = sigla
    ok = {f["properties"]["sigla"] for f in gj.get("features", []) if f["properties"]["sigla"]}
    return gj if len(ok) >= 26 else None


def carregar_geojson() -> dict | None:
    """Arquivo local; se não existir, tenta baixar do IBGE uma única vez (timeout curto)."""
    global _cache_geojson
    if _cache_geojson is not None:
        return _cache_geojson
    arq = config.ARQUIVO_GEOJSON
    try:
        if not arq.exists():
            with urllib.request.urlopen(URL_IBGE, timeout=8) as r:
                arq.parent.mkdir(parents=True, exist_ok=True)
                arq.write_bytes(r.read())
        _cache_geojson = _preparar(json.loads(arq.read_text(encoding="utf-8")))
    except Exception:
        _cache_geojson = None
    return _cache_geojson


def tabela_completa_uf(tab):
    """Garante as 27 UFs na tabela (0 onde não houve acidente) para o mapa não ter 'buracos'."""
    import pandas as pd

    base = pd.DataFrame({"uf": list(NOME_UF)})
    out = base.merge(tab, on="uf", how="left")
    for c in out.columns:
        if c != "uf" and pd.api.types.is_numeric_dtype(out[c]):
            out[c] = out[c].fillna(0)
    out["estado"] = out["uf"].map(NOME_UF)
    out["regiao"] = out["uf"].map(REGIAO_POR_UF)
    return out


def mapa_uf(tab, metrica: str, rotulo: str, titulo: str | None = None, altura: int = 470, casas: int = 0):
    """Devolve (figura, tabela usada). A ordem da tabela é a do índice de pontos do gráfico."""
    t = tabela_completa_uf(tab).reset_index(drop=True)
    escala = [[0, "#EAF2FB"], [0.5, "#4FA3E0"], [1, CORES["principal"]]] if metrica in ("acidentes",) \
        else [[0, "#FFF1F1"], [1, CORES["grave"]]]
    hover = {"estado": True, "uf": False, metrica: f":,.{casas}f", "acidentes": ":,.0f", "mortos": ":,.0f"}
    gj = carregar_geojson()
    if gj is not None:
        fig = px.choropleth(t, geojson=gj, locations="uf", featureidkey="properties.sigla", color=metrica,
                            color_continuous_scale=escala, hover_name="estado", hover_data=hover,
                            labels={metrica: rotulo})
        fig.update_geos(fitbounds="locations", visible=False)
        fig.update_traces(marker_line_color="white", marker_line_width=0.6)
    else:
        t["x"] = t["uf"].map(lambda u: GRADE[u][0])
        t["y"] = t["uf"].map(lambda u: GRADE[u][1])
        fig = px.scatter(t, x="x", y="y", color=metrica, text="uf", color_continuous_scale=escala,
                         hover_name="estado", hover_data=hover, labels={metrica: rotulo})
        fig.update_traces(marker=dict(symbol="square", size=40), textposition="middle center",
                          textfont=dict(color="#1B2430", size=11))
        fig.update_xaxes(visible=False, range=[0.2, 8])
        fig.update_yaxes(visible=False, autorange="reversed")
    fig.update_layout(height=altura, margin=dict(l=0, r=0, t=40 if titulo else 0, b=0), separators=",.",
                      title=dict(text=titulo, x=0, font=dict(size=16, color=CORES["principal"])) if titulo else None,
                      coloraxis_colorbar=dict(title=rotulo), dragmode=False)
    return fig, t, gj is not None


def ufs_selecionadas(evento, tabela) -> list[str]:
    """Extrai as UFs clicadas no mapa (st.plotly_chart com on_select)."""
    try:
        pontos = evento.selection.points
    except Exception:
        return []
    ufs = []
    for p in pontos:
        uf = p.get("location") or p.get("text")
        if uf is None and "point_index" in p:
            uf = tabela.loc[p["point_index"], "uf"]
        if uf in NOME_UF:
            ufs.append(uf)
    return list(dict.fromkeys(ufs))
